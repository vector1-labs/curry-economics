"""Money flows as a graph: who takes a lot, gives little back, and could be routed around.

Nodes are agents. An edge is money paid from one agent to another in a period. The module is agnostic: it
knows nothing about industries, contracts or countries, only dated payments and two labels for each agent: a
job, which says whose take it should be compared with, and a market, which says who could stand in for whom
(two payers in the same market could use each other's suppliers).

What money edges can and cannot show. They do not record what came back the other way (goods, work, risk).
So "gives little back" is never observed. It is inferred from four things that can be measured:

  take         the share of each unit received that the agent does not pass on, above the usual share for
               agents with the same job;
  bypass       the share of the agent's onward payments that go to recipients whom a peer of its own payers
               already pays directly (the system reaches the same recipients without it);
  captivity    how much of their spending the agent's payers route through it (payers with no alternative in
               use);
  persistence  the share of periods in which all three hold at once.

An agent scores high only when all four are high together. Each alone is ordinary: a capital-heavy firm keeps
a lot, a wholesaler is bypassable for some customers, a small town has one supplier. The score is a lead for a
person to judge, never a verdict.

The efficient network (Physarum). `efficient_throughput` grows the cheapest network that carries the same
money from the same original payers to the same final recipients, with the slime-mold rule of Tero and
co-authors: flux through a tube thickens it, and a tube carrying little thins. Passing through an agent costs
the share it keeps. Payers may use any edge a peer uses. An agent that carries much more in the real graph than
in the efficient one is being routed around. This is a second, system-wide reading of "bypass".

Fixed on 23 December 2026 before the first test. No setting was tuned.
"""
from __future__ import annotations

import collections
import math


class FlowGraph:
    def __init__(self):
        self.job = {}                                         # agent -> job label (whose take it is compared with)
        self.market = {}                                      # agent -> market label (who could stand in for whom)
        self.final = set()                                    # final recipients: what they keep is the point of the payment
        self.source = set()                                   # original payers: money enters the graph here
        self.flow = collections.defaultdict(float)            # (period, payer, payee) -> amount

    def add_agent(self, name, job, market="", final=False, source=False):
        self.job[name] = job
        self.market[name] = market
        if final:
            self.final.add(name)
        if source:
            self.source.add(name)

    def pay(self, period, payer, payee, amount):
        if amount > 0:
            self.flow[(period, payer, payee)] += amount

    def periods(self):
        return sorted({p for p, _, _ in self.flow})

    def view(self, period):
        """(payers of each agent, payees of each agent) for one period, as dicts of dicts."""
        ins, outs = collections.defaultdict(dict), collections.defaultdict(dict)
        for (p, a, b), x in self.flow.items():
            if p == period:
                ins[b][a] = ins[b].get(a, 0.0) + x
                outs[a][b] = outs[a].get(b, 0.0) + x
        return ins, outs

    def scored(self):
        return [v for v in self.job if v not in self.final and v not in self.source]


def _median(xs):
    xs = sorted(xs)
    return xs[len(xs) // 2] if xs else 0.0


def period_scores(g, period):
    ins, outs = g.view(period)
    take = {}
    for v in g.scored():
        got = sum(ins[v].values()) if v in ins else 0.0
        if got > 0:
            take[v] = min(1.0, max(0.0, (got - sum(outs.get(v, {}).values())) / got))
    usual = {}
    for job in {g.job[v] for v in take}:
        usual[job] = _median([take[v] for v in take if g.job[v] == job])
    out = {}
    for v in take:
        got, paid = sum(ins[v].values()), sum(outs.get(v, {}).values())
        payer_kinds = {(g.job[a], g.market[a]) for a in ins[v]}
        direct = sum(x for b, x in outs.get(v, {}).items() if any(w != v and (g.job[w], g.market[w]) in payer_kinds for w in ins.get(b, {})))
        captive = sum(x * (x / sum(outs[a].values())) for a, x in ins[v].items()) / got
        excess = max(0.0, take[v] - usual[g.job[v]])
        bypass = direct / paid if paid > 0 else 0.0
        out[v] = {"inflow": got, "take": take[v], "excess_take": excess, "bypass": bypass, "captivity": captive,
                  "score": excess * bypass * captive}
    return out


def scores(g):
    """Per agent, over all periods: means of the four readings, the combined score, and money at stake."""
    per = {p: period_scores(g, p) for p in g.periods()}
    out = {}
    for v in g.scored():
        rows = [per[p][v] for p in per if v in per[p]]
        if not rows:
            continue
        n = len(rows)
        persistence = sum(r["score"] > 0 for r in rows) / n
        mean = lambda k: sum(r[k] for r in rows) / n
        out[v] = {"periods": n, "inflow": sum(r["inflow"] for r in rows), "take": mean("take"), "excess_take": mean("excess_take"),
                  "bypass": mean("bypass"), "captivity": mean("captivity"), "persistence": persistence,
                  "score": mean("score") * persistence,
                  "money_at_stake": sum(r["score"] * r["inflow"] for r in rows) * persistence}
    return out


def efficient_throughput(g, period, rounds=120, eps=0.01):
    """Share of its component's money each agent carries in the real graph and in the slime-mold network.

    Returns {agent: (actual share, efficient share)}. Needs numpy.
    """
    import numpy as np
    ins, outs = g.view(period)
    ps = period_scores(g, period)
    edges = set()
    for a in outs:
        for b in outs[a]:
            edges.add((a, b))
    by_job = collections.defaultdict(list)
    for a in outs:
        by_job[(g.job[a], g.market[a])].append(a)
    for a in [a for a in outs if a in g.source]:              # a payer may use any edge a peer in its market uses
        for peer in by_job[(g.job[a], g.market[a])]:
            for b in outs[peer]:
                edges.add((a, b))
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in edges:
        parent[find(a)] = find(b)
    comps = collections.defaultdict(list)
    for x in list(parent):
        comps[find(x)].append(x)
    result = {}
    for nodes in comps.values():
        idx = {v: i for i, v in enumerate(nodes)}
        es = [(a, b) for a, b in edges if a in idx and b in idx]
        supply = np.zeros(len(nodes))
        put = sum(sum(outs[v].values()) for v in nodes if v in g.source and v in outs)
        got = sum(sum(ins[v].values()) for v in nodes if v in g.final and v in ins)
        if put <= 0 or got <= 0:
            continue
        for v in nodes:
            if v in g.source and v in outs:
                supply[idx[v]] += sum(outs[v].values()) / put
            if v in g.final and v in ins:
                supply[idx[v]] -= sum(ins[v].values()) / got
        length = np.array([eps + (-math.log(1.0 - min(0.95, ps[b]["take"])) if b in ps else 0.0) for a, b in es])
        ia = np.array([idx[a] for a, b in es])
        ib = np.array([idx[b] for a, b in es])
        d = np.ones(len(es))
        q = np.zeros(len(es))
        for _ in range(rounds):
            c = d / length
            lap = np.zeros((len(nodes), len(nodes)))
            np.add.at(lap, (ia, ia), c)
            np.add.at(lap, (ib, ib), c)
            np.add.at(lap, (ia, ib), -c)
            np.add.at(lap, (ib, ia), -c)
            lap[0, :] = 0.0
            lap[0, 0] = 1.0
            rhs = supply.copy()
            rhs[0] = 0.0
            pressure = np.linalg.solve(lap + 1e-12 * np.eye(len(nodes)), rhs)
            q = c * (pressure[ia] - pressure[ib])
            d = 0.5 * d + 0.5 * np.abs(q)
        through = collections.defaultdict(float)
        for (a, b), x in zip(es, q):
            through[b] += max(0.0, x)
            through[a] += max(0.0, -x)
        for v in nodes:
            if v in ps:
                result[v] = (ps[v]["inflow"] / put, through[v])
    return result


def overuse(g):
    """Per agent: the share of its real throughput the efficient network does without, averaged over periods."""
    acc = collections.defaultdict(list)
    for p in g.periods():
        for v, (actual, efficient) in efficient_throughput(g, p).items():
            acc[v].append(max(0.0, actual - efficient) / actual if actual > 0 else 0.0)
    return {v: sum(x) / len(x) for v, x in acc.items()}
