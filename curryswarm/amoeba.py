"""Amoebas on a graph: a swarm that explores a system it cannot see whole.

The searcher starts knowing only a few entry nodes. Looking at a node ("expanding" it) costs
one unit of budget and reveals the edges that touch it. Every search policy below uses the
same budget and the same detector: an edge is flagged when it is far cheaper than other
revealed edges of its kind (a robust z-score). The policies differ only in where they look next.

  amoeba   crawls along edges; leaves a trace where it finds something; the trace evaporates;
           starving amoebas are re-seeded where the trace is strongest (reinforce and decay)
  walker   the same crawl with no trace and no recruitment
  bfs      breadth-first crawl outward from the entry nodes
  uniform  looks at nodes in random order (needs a full list of nodes, which the others do not)

The question the experiment asks: does self-organization find more weaknesses per unit of budget?
"""
from __future__ import annotations

import math
import random
from collections import defaultdict, deque

from .orggraph import OrgGraph

FLAG_Z = 3.0
MIN_SAMPLES = 8


class Knowledge:
    """What a searcher has revealed so far, plus the shared detector."""

    def __init__(self, g: OrgGraph):
        self.g = g
        self.expanded = set()
        self.known = set()                       # node ids the searcher has heard of
        self.fresh = set()                       # known but not yet looked at
        self.revealed = set()                    # edge indices
        self.costs = defaultdict(list)           # kind -> costs of revealed edges
        self._stats = {}                         # kind -> (sample count when computed, median, MAD)

    def expand(self, nid) -> list:
        """Look at a node. Returns the newly revealed edge indices."""
        if nid in self.expanded:
            return []
        self.expanded.add(nid)
        self.known.add(nid)
        self.fresh.discard(nid)
        new = []
        for i in self.g.incident[nid]:
            if i not in self.revealed:
                self.revealed.add(i)
                s, d, kind, cost = self.g.edges[i]
                self.costs[kind].append(cost)
                for n in (s, d):
                    if n not in self.known:
                        self.known.add(n)
                        self.fresh.add(n)
                new.append(i)
        return new

    def _kind_stats(self, kind: str, exact: bool = False):
        xs = self.costs[kind]
        cached = self._stats.get(kind)
        if cached and not exact and len(xs) < cached[0] * 1.1 + 2:
            return cached
        ys = sorted(xs)
        med = ys[len(ys) // 2]
        mad = sorted(abs(x - med) for x in ys)[len(ys) // 2]
        self._stats[kind] = (len(xs), med, mad)
        return self._stats[kind]

    def cheapness(self, i: int, exact: bool = False) -> float:
        """Robust z-score of how much cheaper this edge is than other revealed edges of its kind."""
        _, _, kind, cost = self.g.edges[i]
        if len(self.costs[kind]) < MIN_SAMPLES:
            return 0.0
        _, med, mad = self._kind_stats(kind, exact)
        if mad < 1e-9:
            return 0.0
        return (med - cost) / (1.4826 * mad)

    def food(self, nid, new_edges) -> float:
        return sum(max(0.0, self.cheapness(i) - 2.0) for i in new_edges)

    def findings(self) -> list:
        return [frozenset([i]) for i in self.flagged()]

    def flagged(self) -> set:
        for kind in self.costs:
            if len(self.costs[kind]) >= MIN_SAMPLES:
                self._kind_stats(kind, exact=True)
        return {i for i in self.revealed if self.cheapness(i) >= FLAG_Z}


def _poisson_cdf(k: int, lam: float) -> float:
    term = total = math.exp(-lam)
    for i in range(1, k + 1):
        term *= lam / i
        total += term
    return total


def _fact_key(fact: str) -> str:
    return fact.split(">")[0] if ">" in fact else fact.split(":")[0]


def _too_rare_p(k: int, na: int, nb: int, n: int) -> float:
    """Chance of seeing a pair k times or fewer if the two facts were unrelated.

    Poisson for ordinary sizes. For large expected counts the Poisson term underflows and is the wrong
    shape anyway (two facts that nearly every node has must nearly always coincide), so use a normal
    approximation with the exact variance of drawing without replacement.
    """
    lam = na * nb / n
    if lam <= 500:
        return _poisson_cdf(k, lam)
    var = na * nb * (n - na) * (n - nb) / (n * n * max(1, n - 1))
    if var < 1e-9:
        return 1.0
    return 0.5 * math.erfc(-(k + 0.5 - lam) / math.sqrt(2 * var))


PAIR_P = 1e-3          # a pair of facts about a node is surprising when it is this unlikely to be so rare by chance
PAIR_MIN_EXPECTED = 5.0
PAIR_MAX_LIFT = 0.5    # v0.9: and it must turn up at most half as often as its parts predict
RARE_SHARE = 0.01      # v0.9: a fact this uncommon among nodes of one label is a finding
RARE_MIN_NODES = 200


class LearnedKnowledge(Knowledge):
    """A searcher that is not told what a problem looks like. It learns what is normal from what
    it has revealed and treats departures as findings. Two generic descriptions are learned:

      edges  the cost of an edge, given its kind and the label of what it leads to (two-sided)
      nodes  which pairs of facts about a node go together. A fact is "has an edge of kind K to
             something labelled L". A pair that turns up far less often than its parts predict,
             and yet turns up on this node, is surprising.

    Neither description names a problem type, a direction of cost, or any role or system.
    """

    def __init__(self, g: OrgGraph):
        super().__init__(g)
        self.n_nodes = defaultdict(int)                     # node label -> nodes looked at
        self.n_fact = defaultdict(int)                      # (node label, fact) -> count
        self.n_pair = defaultdict(int)                      # (node label, fact a, fact b) -> count
        self.n_key = defaultdict(int)                       # (node type, fact key) -> nodes that have any fact with this key
        self.n_fact_type = defaultdict(int)                 # (node type, fact) -> count
        self.fair_look = True                               # set False by a policy for looks that should not feed the picture of normal
        self.infer = False                                  # v0.11 option: judge nodes not yet looked at from the edges already revealed around them
        self.rare_facts = False                             # v0.9 option: a fact fewer than 1 in 100 like nodes have is a finding
        self.local_context = False                          # v0.9 option: judge an edge's cost against the node's own record when it has one
        self.feedback = False                               # True: a reviewer's verdicts teach the swarm which kinds of finding are harmless
        self.audit_every = 0                                # v0.10: show every Nth finding of a suppressed kind anyway (0 = never)
        self.stake_guard = False                            # v0.10: show a suppressed-kind finding if more is at stake than anything waved through
        self._decided, self._forced = set(), set()
        self._kind_seen = defaultdict(int)
        self._max_waved = defaultdict(float)
        self.verdicts = defaultdict(lambda: [0, 0])         # finding signature -> [harmless verdicts, problem verdicts]
        self.shown = set()                                  # findings a reviewer has already seen
        self.hits = set()                                   # planted edges confirmed by the reviewer
        self.wasted = 0                                     # findings shown to the reviewer that were harmless

    def _label(self, nid):
        return self.g.nodes[nid].get("label", self.g.nodes[nid]["type"])

    def _facts(self, nid) -> dict:
        facts = defaultdict(list)
        if nid not in self.expanded:                        # v0.11: a node not yet looked at is known only through revealed edges
            for i in self.g.incident[nid]:
                if i in self.revealed:
                    s, d, kind, _ = self.g.edges[i]
                    facts[kind + ">" + self._label(d if s == nid else s)].append(i)
            return facts
        for i in self.g.incident[nid]:
            s, d, kind, _ = self.g.edges[i]
            facts[kind + ">" + self._label(d if s == nid else s)].append(i)
        for fact in self.g.nodes[nid].get("facts", ()):     # plain facts recorded on the node itself
            facts[fact] = list(self.g.incident[nid])
        return facts

    def expand(self, nid) -> list:
        if nid in self.expanded:
            return []
        self.expanded.add(nid)
        self.known.add(nid)
        self.fresh.discard(nid)
        new = []
        for i in self.g.incident[nid]:
            if i not in self.revealed:
                self.revealed.add(i)
                s, d, kind, cost = self.g.edges[i]
                self.costs[kind].append(cost)
                self.costs[(kind, self._label(d))].append(cost)
                if self.local_context:
                    self.costs[(kind, "@", s)].append(cost)
                for n in (s, d):
                    if n not in self.known:
                        self.known.add(n)
                        self.fresh.add(n)
                new.append(i)
        if not self.fair_look:          # v0.11: a look chosen because trouble was nearby is not a fair sample of what is normal
            return new
        nl = self._label(nid)
        facts = sorted(self._facts(nid))
        self.n_nodes[nl] += 1
        nt = self.g.nodes[nid]["type"]
        for x in facts:
            self.n_fact[(nl, x)] += 1
            self.n_fact_type[(nt, x)] += 1
        for key in {_fact_key(x) for x in facts}:
            self.n_key[(nt, key)] += 1
        for ai in range(len(facts)):
            for bi in range(ai + 1, len(facts)):
                self.n_pair[(nl, facts[ai], facts[bi])] += 1
        return new

    def signed_z(self, i: int, exact: bool = False) -> float:
        """How far an edge's cost sits from normal, in the most specific context with enough samples. Positive is cheap."""
        s, d, kind, cost = self.g.edges[i]
        key = (kind, "@", s)
        if not (self.local_context and len(self.costs[key]) >= MIN_SAMPLES):
            key = (kind, self._label(d))
            if len(self.costs[key]) < MIN_SAMPLES:
                key = kind
                if len(self.costs[key]) < MIN_SAMPLES:
                    return 0.0
        _, med, mad = self._kind_stats(key, exact)
        if mad < 1e-9:
            return 0.0
        return (med - cost) / (1.4826 * mad)

    def rare(self, nid) -> list:
        """Facts on this node that fewer than 1 in 100 comparable nodes have. Returns [(fact, edges involved)].

        Comparable means: nodes of the same type that record this kind of fact at all. "No callback" is
        judged against every event that records whether a callback was done.
        """
        if not self.rare_facts:
            return []
        nt = self.g.nodes[nid]["type"]
        out = []
        for x, edges in sorted(self._facts(nid).items()):
            n = self.n_key[(nt, _fact_key(x))]
            if n >= RARE_MIN_NODES and self.n_fact_type[(nt, x)] < RARE_SHARE * n:
                if self.infer and _poisson_cdf(self.n_fact_type[(nt, x)], RARE_SHARE * n) >= 0.05:
                    continue        # with inference one noisy estimate flags every node that shares the fact, so ask for confidence
                out.append((x, edges))
        return out

    def cheapness(self, i: int, exact: bool = False) -> float:
        """Surprise of an edge's cost in either direction."""
        return abs(self.signed_z(i, exact))

    # A finding's signature says what kind of finding it is, without saying where: the coarse one for the
    # whole organization, the fine one for a single department.
    def _edge_signature(self, i: int):
        s, d, kind, _ = self.g.edges[i]
        coarse = ("edge", kind, self._label(d), "cheap" if self.signed_z(i) > 0 else "dear")
        return coarse, coarse + (self.g.nodes[s]["dept"],)

    def _pair_signature(self, nid, a, b):
        coarse = ("pair", self._label(nid), a, b)
        return coarse, coarse + (self.g.nodes[nid]["dept"],)

    def suppressed(self, coarse, fine) -> bool:
        """A kind of finding is dropped once a reviewer has called it harmless a few times and never called it a problem."""
        if not self.feedback:
            return False
        h, p = self.verdicts[fine]
        if h >= 2 and p == 0:
            return True
        h, p = self.verdicts[coarse]
        return h >= 3 and p == 0

    def _stake(self, f) -> float:
        stake = getattr(self.g, "stake", None)
        return max((stake.get(i, 0.0) for i in f), default=0.0) if stake else 0.0

    def _hidden(self, f, coarse, fine) -> bool:
        """Is this finding kept from the reviewer? Suppressed kinds are, with two safeguards (both off by default)."""
        if not self.suppressed(coarse, fine):
            return False
        if f in self._forced:
            return False
        if f not in self._decided:
            self._decided.add(f)
            self._kind_seen[coarse] += 1
            if (self.audit_every and self._kind_seen[coarse] % self.audit_every == 0) or \
               (self.stake_guard and self._stake(f) > self._max_waved[coarse]):
                self._forced.add(f)
                return False
        return True

    def review(self):
        """Show every new finding to a reviewer, who is assumed to be right. Record the verdict against its kind."""
        for f, coarse, fine in self.findings_detailed():
            if f in self.shown:
                continue
            self.shown.add(f)
            touched = f & self.g.planted
            if touched:
                self.hits |= touched
            else:
                self.wasted += 1
                self._max_waved[coarse] = max(self._max_waved[coarse], self._stake(f))
            for key in (coarse, fine):
                self.verdicts[key][1 if touched else 0] += 1

    def odd_pairs(self, nid) -> list:
        """Pairs of facts on this node that almost never go together. Returns [(fact a, fact b, edges involved)]."""
        nl = self._label(nid)
        n = self.n_nodes[nl]
        if n < 20:
            return []
        facts = self._facts(nid)
        names = sorted(facts)
        out = []
        for ai in range(len(names)):
            for bi in range(ai + 1, len(names)):
                a, b = names[ai], names[bi]
                na, nb = self.n_fact[(nl, a)], self.n_fact[(nl, b)]
                if na * nb / n < PAIR_MIN_EXPECTED:
                    continue
                seen = self.n_pair[(nl, a, b)]
                if seen <= PAIR_MAX_LIFT * na * nb / n and _too_rare_p(seen, na, nb, n) < PAIR_P:
                    out.append((a, b, facts[a] + facts[b]))
        return out

    def food(self, nid, new_edges) -> float:
        f = 0.0
        for i in new_edges:
            z = self.cheapness(i)
            if z > 2.0 and not (self.feedback and self.suppressed(*self._edge_signature(i))):
                f += z - 2.0
        for a, b, _ in self.odd_pairs(nid):
            if not self.suppressed(*self._pair_signature(nid, a, b)):
                f += 2.0
        for x, _ in self.rare(nid):
            if not self.suppressed(*self._pair_signature(nid, x, "")):
                f += 2.0
        return f

    def findings_detailed(self) -> list:
        """Every current finding the reviewer may see: (edges involved, coarse signature, fine signature)."""
        for key in self.costs:
            if len(self.costs[key]) >= MIN_SAMPLES:
                self._kind_stats(key, exact=True)
        out = []

        def add(f, c, fn):
            if not self._hidden(f, c, fn):
                out.append((f, c, fn))

        for i in self.revealed:
            if self.cheapness(i) >= FLAG_Z:
                add(frozenset([i]), *self._edge_signature(i))
        for nid in (sorted(self.known) if self.infer else self.expanded):
            for a, b, edges in self.odd_pairs(nid):
                add(frozenset(edges), *self._pair_signature(nid, a, b))
            for x, edges in self.rare(nid):
                add(frozenset(edges), *self._pair_signature(nid, x, ""))
        return out

    def findings(self) -> list:
        """Every finding as a set of edges: one per surprising edge, one per surprising pair on a node."""
        return [f for f, _, _ in self.findings_detailed()]


def _score(k: Knowledge) -> tuple:
    """(planted problems found, false findings, found by problem type)."""
    planted = k.g.planted
    if getattr(k, "reviewing", False):          # v0.8: count what a reviewer has been shown so far
        k.review()
        hit, false = set(k.hits), k.wasted
    else:
        hit, false = set(), 0
        for f in k.findings():
            touched = f & planted
            if touched:
                hit |= touched
            else:
                false += 1
    types = getattr(k.g, "planted_type", {})
    by_type = defaultdict(int)
    for i in hit:
        by_type[types.get(i, "cheap_edge")] += 1
    return len(hit), false, dict(by_type)


def search(g: OrgGraph, policy: str, budget: int, seed: int = 0, n_entries: int = 10, checkpoints: list | None = None,
           n_amoebas: int = 20, trace_pull: float = 3.0, novelty: float = 3.0, starve_after: int = 6,
           evaporation: float = 0.03, recruit: float = 0.7, learned: bool = False,
           hindsight: bool = False, review_every: int = 5, hindsight_food: float = 3.0,
           feedback: str | None = None, show_every: int = 25, options: dict | None = None, return_knowledge: bool = False, extra=None,
           curiosity: float = 0.05, trace_weight: float = 0.02, info_floor: float = 0.05):
    """Run one policy. Returns [(budget used, planted problems found, false findings, found by type)] per checkpoint.

    learned=False: the searcher is told that a problem is an edge far cheaper than others of its kind (v0.6).
    learned=True:  the searcher learns what is normal and treats departures as findings (v0.7).
    feedback=None:  findings are scored as they stand at each checkpoint (v0.6 and v0.7).
    feedback="off": every `show_every` looks, new findings go to a reviewer. Scores count problems the reviewer
                   has confirmed and harmless findings the reviewer was shown. The swarm ignores the verdicts.
    feedback="on":  the same, and the swarm stops raising, and stops feeding on, kinds of finding the reviewer
                   has called harmless. Needs learned=True.
    hindsight=True: amoebas only. Every few rounds the swarm looks again at everything it has revealed.
                   Something that looked normal when first seen may be recognised later, once more of
                   the system is known. Trace is laid where such late findings sit.
    """
    rng = random.Random(seed)
    k = (LearnedKnowledge if learned else Knowledge)(g)
    for name, value in (options or {}).items():
        setattr(k, name, value)
    if feedback is not None:
        k.reviewing = True
        k.feedback = feedback == "on"
    all_nodes = sorted(g.nodes)
    entries = random.Random(seed + 7919).sample(all_nodes, n_entries)     # same entry nodes for every policy
    k.known.update(entries)
    k.fresh.update(entries)
    checkpoints = sorted(checkpoints or [budget])
    out, used = [], 0

    def spend(nid):
        nonlocal used
        new = k.expand(nid)
        used += 1
        if feedback is not None and used % show_every == 0:
            k.review()
        while checkpoints and used >= checkpoints[0]:
            out.append((checkpoints.pop(0),) + _score(k) + ((extra(k),) if extra else ()))
        return new

    if policy == "uniform":
        order = all_nodes[:]
        rng.shuffle(order)
        for nid in order[:budget]:
            spend(nid)
    elif policy == "bfs":
        queue, seen = deque(entries), set(entries)
        while queue and used < budget:
            nid = queue.popleft()
            spend(nid)
            for v in g.neighbours(nid):
                if v not in seen:
                    seen.add(v)
                    queue.append(v)
    elif policy in ("amoeba", "walker"):
        use_trace = policy == "amoeba"
        trace = defaultdict(float)
        pos = [rng.choice(entries) for _ in range(n_amoebas)]
        hunger = [0] * n_amoebas
        idle_rounds = rounds = 0
        seen_findings = set()
        while used < budget and idle_rounds < 200:
            spent_before = used
            rounds += 1
            if hindsight and use_trace and rounds % review_every == 0:
                for f in k.findings():
                    if f not in seen_findings:
                        seen_findings.add(f)
                        for i in f:
                            for n in g.edges[i][:2]:
                                trace[n] += hindsight_food
                                for v in g.neighbours(n):
                                    trace[v] += 0.5 * hindsight_food
            for a in range(n_amoebas):
                if used >= budget:
                    break
                u = pos[a]
                food = 0.0
                if u not in k.expanded:
                    food = k.food(u, spend(u))
                if food > 0:
                    hunger[a] = 0
                    if use_trace:
                        trace[u] += food
                        for v in g.neighbours(u):
                            trace[v] += 0.5 * food
                else:
                    hunger[a] += 1
                if hunger[a] > starve_after:
                    hunger[a] = 0
                    hot = [n for n in trace if trace[n] > 0.05 and n in k.fresh] if use_trace else []
                    if hot and rng.random() < recruit:
                        hot.sort()
                        pos[a] = rng.choices(hot, weights=[trace[n] for n in hot])[0]
                    elif k.fresh:
                        pos[a] = rng.choice(sorted(k.fresh)) if len(k.fresh) < 50 else rng.sample(sorted(k.fresh), 1)[0]
                    continue
                nbrs = g.neighbours(u)
                if not nbrs:
                    continue
                weights = [(novelty if v not in k.expanded else 1.0) * (1.0 + (trace_pull * trace[v] if use_trace else 0.0)) for v in nbrs]
                pos[a] = rng.choices(nbrs, weights=weights)[0]
            if use_trace:
                for n in list(trace):
                    trace[n] *= 1.0 - evaporation
                    if trace[n] < 1e-3:
                        del trace[n]
            idle_rounds = idle_rounds + 1 if used == spent_before else 0
    elif policy == "forager":
        # v0.11. One swarm with a shared picture, choosing each look by what it expects to learn from it.
        # Three things are learned as it goes, all per node label:
        #   reach   how many edges a look at such a node reveals (a look at a role shows everyone who holds it)
        #   yield   how many findings a look at such a node has produced
        #   trace   where findings have turned up nearby (as for amoebas)
        # A look is worth: (edges it should newly reveal, relative to an average look) x (findings per look so far)
        #                  + the label's yield, with a bonus for labels barely tried + trace.
        # Within a label the node is picked at random, so that what is learned about a label comes from a fair sample.
        trace = defaultdict(float)
        rev = defaultdict(int)                      # node -> revealed edges touching it
        pool = defaultdict(list)                    # label -> fresh nodes
        where = {}                                  # node -> index in its pool
        rev_sum = defaultdict(int)                  # label -> revealed edges touching its fresh nodes
        looks, got, reach = defaultdict(int), defaultdict(float), defaultdict(float)
        registered, seen_findings = set(), set()
        t = total_yield = total_reach = 0

        def register(n):
            registered.add(n)
            if n in k.fresh:
                lab = k._label(n)
                where[n] = len(pool[lab])
                pool[lab].append(n)
                rev_sum[lab] += rev[n]

        def unpool(n):
            lab = k._label(n)
            i = where.pop(n)
            last = pool[lab].pop()
            if last != n:
                pool[lab][i] = last
                where[last] = i
            rev_sum[lab] -= rev[n]

        def bump(n):
            rev[n] += 1
            if n in where:
                rev_sum[k._label(n)] += 1

        def value(lab, revealed, extra_trace=0.0):
            tried = looks[lab]
            expect = (reach[lab] / tried) if tried else max_reach
            new_info = max(0.0, expect - revealed)
            per_look = max(info_floor, (total_yield + 1.0) / (t + 20.0))     # information keeps a floor value before anything is found
            ucb = (got[lab] / tried if tried else 0.0) + curiosity * math.sqrt(math.log(t + 2.0) / (tried + 1.0))
            return new_info / avg_reach * per_look + ucb + trace_weight * extra_trace

        for n in entries:
            register(n)
        while used < budget and k.fresh:
            avg_reach = max(1e-9, (total_reach / t) if t else 1.0)
            max_reach = max([reach[l] / looks[l] for l in looks if looks[l]] or [avg_reach])
            best, best_v = None, -1.0
            for lab in pool:
                if pool[lab]:
                    v = value(lab, rev_sum[lab] / len(pool[lab]))
                    if v > best_v:
                        best, best_v = ("label", lab), v
            for n in (trace if trace_weight > 0 else ()):
                if n in where:
                    v = value(k._label(n), rev[n], trace[n])
                    if v > best_v:
                        best, best_v = ("node", n), v
            if best is None:
                break
            u = best[1] if best[0] == "node" else pool[best[1]][rng.randrange(len(pool[best[1]]))]
            lab = k._label(u)
            unpool(u)
            k.fair_look = best[0] == "label"
            new = spend(u)
            k.fair_look = True
            for i in new:
                s_, d_ = g.edges[i][:2]
                other = d_ if s_ == u else s_
                rev[u] += 1
                bump(other)
                if other not in registered:
                    register(other)
            found = sum(1 for i in new if k.cheapness(i) >= FLAG_Z) + len(k.odd_pairs(u)) + len(k.rare(u))
            food = k.food(u, new)
            t += 1
            looks[lab] += 1
            got[lab] += found
            info = len(new) + len(g.nodes[u].get("facts", ()))          # what the look taught: new edges plus the node's own facts
            reach[lab] += info + (rev[u] - len(new))                     # stored as the node's full size, so "expected minus already revealed" is what is left
            total_yield += found
            total_reach += info
            if food > 0:
                for v in g.neighbours(u):
                    trace[v] += 0.5 * food
            if t % 20 == 0:
                for n in list(trace):
                    trace[n] *= 1.0 - evaporation
                    if trace[n] < 1e-3:
                        del trace[n]
    elif policy == "dijkstra":
        # v0.12. Look where an intruder would get to first: always the unlooked node that is cheapest to reach
        # from the entry points over the edges revealed so far (Dijkstra's shortest-path order).
        import heapq
        dist = {n: 0.0 for n in entries}
        heap = [(0.0, i, n) for i, n in enumerate(entries)]
        heapq.heapify(heap)
        tick = len(entries)
        while heap and used < budget:
            d, _, u = heapq.heappop(heap)
            if u in k.expanded or d > dist.get(u, float("inf")):
                continue
            spend(u)
            for i in g.incident[u]:
                s_, d_, _, cost = g.edges[i]
                v = d_ if s_ == u else s_
                nd = d + max(cost, 0.0)
                if v not in k.expanded and nd < dist.get(v, float("inf")):
                    dist[v] = nd
                    tick += 1
                    heapq.heappush(heap, (nd, tick, v))
    else:
        raise ValueError(policy)
    while checkpoints:                      # a policy that ran out of reachable nodes keeps its last score
        out.append((checkpoints.pop(0),) + _score(k) + ((extra(k),) if extra else ()))
    return (out, k) if return_knowledge else out
