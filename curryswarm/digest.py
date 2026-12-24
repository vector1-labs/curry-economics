"""Summary trees: read digests first and open only the branches that hold something (the Merkle-tree idea).

A blockchain does not reread its history to check it. Records are grouped under digests, digests under
digests, and a reader compares from the top down, opening only branches that differ. Here the digest of
a group of records is statistical: how many records, how often each fact and each pair of facts occurs,
and a histogram of amounts. Digests are assumed to be kept up to date as records are written, the way a
Merkle root is. A reader who holds the top digest knows what is rare overall, and can then tell from a
group's digest whether the group holds a candidate, without reading its records.

This module counts what such a reader has to read. It does not change what is found.
"""
from __future__ import annotations


def tree_reads(flagged: set, n_leaves: int, branching: int = 8) -> dict:
    """Reads needed to reach every flagged leaf in a tree over leaves 0..n_leaves-1.

    Opening a group costs one read per child: a digest for an inner child, the record itself for a leaf.
    """
    height = 0
    while branching ** height < n_leaves:
        height += 1
    flagged = sorted(flagged)
    digests, records = 1, 0                                  # the top digest

    def has_flag(lo, hi):
        import bisect
        i = bisect.bisect_left(flagged, lo)
        return i < len(flagged) and flagged[i] < hi

    stack = [(height, 0)]
    while stack:
        level, start = stack.pop()
        span = branching ** (level - 1)
        for c in range(branching):
            lo = start + c * span
            if lo >= n_leaves:
                break
            if level == 1:
                records += 1
            else:
                digests += 1
                if has_flag(lo, min(lo + span, n_leaves)):
                    stack.append((level - 1, lo))
    return {"digests": digests, "records": records, "reads": digests + records, "leaves": n_leaves}


# ---------------------------------------------------------------------------------------------
# v0.13: the summary tree built for real on the ledger graph.
#
# Layout: one top digest, one digest per payee, and under each payee a tree of its events in time
# order. A digest holds, for the events below it: how many of each kind, how often each fact occurs,
# how often each pair of facts occurs, and a histogram of payment amounts per rail (bins of 0.05 in
# log10, about 12% wide). Nothing in a digest names an event.
#
# The reader applies the same three descriptions as the full read (rare fact, odd pair, odd amount)
# but only ever sees digests and the records it chooses to open. Rare facts and odd pairs come out
# exactly as in a full read, because the top digest holds the exact counts. Odd amounts are
# approximate, because the reader has histograms where the full read has every amount.
# ---------------------------------------------------------------------------------------------
import math
from collections import Counter, defaultdict

BIN = 0.05


class Digest:
    __slots__ = ("n", "facts", "pairs", "keys", "hist")

    def __init__(self):
        self.n = Counter()                 # event kind -> events
        self.facts = Counter()             # (kind, fact) -> events
        self.pairs = Counter()             # (kind, fact a, fact b) -> events
        self.keys = Counter()              # fact key -> events that record it
        self.hist = defaultdict(Counter)   # rail -> bin -> payments

    def add_record(self, rec):
        kind, facts = rec["kind"], rec["facts"]
        self.n[kind] += 1
        for i, a in enumerate(facts):
            self.facts[(kind, a)] += 1
            for b in facts[i + 1:]:
                self.pairs[(kind, a, b)] += 1
        for key in {_key(x) for x in facts}:
            self.keys[key] += 1
        if rec["rail"]:
            self.hist[rec["rail"]][math.floor(rec["log_amount"] / BIN)] += 1

    def merge(self, other):
        self.n.update(other.n)
        self.facts.update(other.facts)
        self.pairs.update(other.pairs)
        self.keys.update(other.keys)
        for rail, h in other.hist.items():
            self.hist[rail].update(h)


def _key(fact: str) -> str:
    return fact.split(">")[0] if ">" in fact else fact.split(":")[0]


def _hist_stats(h: Counter):
    """Median and MAD read off a histogram, taking each bin at its centre."""
    n = sum(h.values())
    if n == 0:
        return None

    def quantile_centre(counts, q):
        acc = 0
        for b in sorted(counts):
            acc += counts[b]
            if acc > q * n:
                return b
        return max(counts)

    med_bin = quantile_centre(h, 0.5)
    dev = Counter()
    for b, c in h.items():
        dev[abs(b - med_bin)] += c
    mad_bins = quantile_centre(dev, 0.5)
    return (med_bin + 0.5) * BIN, mad_bins * BIN, n


def ledger_records(g) -> list:
    """Each event of a ledger graph as a plain record, in time order, with the facts a full read would give it."""
    out = []
    for nid, ev in g.event.items():
        facts, rail, amount = list(g.nodes[nid].get("facts", ())), None, 0.0
        for i in g.incident[nid]:
            s, d, kind, cost = g.edges[i]
            other = d if s == nid else s
            facts.append(kind + ">" + g.nodes[other]["label"])
            if kind.startswith("paid_by:"):
                rail, amount = kind, cost
        out.append({"id": nid, "kind": ev["kind"], "facts": sorted(set(facts)), "rail": rail, "log_amount": amount, "payee": g.nodes[nid]["dept"], "t": ev["t"]})
    return out


def audit_with_digests(g, branching: int = 4, min_local: int = 8, flag_z: float = 3.0) -> dict:
    """Audit a ledger graph by reading digests top down. Returns what was flagged and what had to be read."""
    from .amoeba import _too_rare_p, PAIR_P, PAIR_MIN_EXPECTED, PAIR_MAX_LIFT, RARE_SHARE, RARE_MIN_NODES

    records = ledger_records(g)
    by_payee = defaultdict(list)
    for r in records:
        by_payee[r["payee"]].append(r)

    def build(recs):                                        # (digest, children or None, records or None)
        d = Digest()
        if len(recs) <= branching:
            for r in recs:
                d.add_record(r)
            return (d, None, recs)
        size = math.ceil(len(recs) / branching)
        kids = [build(recs[i:i + size]) for i in range(0, len(recs), size)]
        for k in kids:
            d.merge(k[0])
        return (d, kids, None)

    payee_trees = {p: build(sorted(rs, key=lambda r: r["t"])) for p, rs in by_payee.items()}
    top = Digest()
    for t in payee_trees.values():
        top.merge(t[0])

    reads = {"digests": 1, "records": 0}
    # what the top digest says is rare or odd, with exact counts
    rare = {x for (kind, x) in top.facts
            if top.keys[_key(x)] >= RARE_MIN_NODES and sum(top.facts[(k2, x)] for k2 in top.n) < RARE_SHARE * top.keys[_key(x)]}
    odd = set()
    for (kind, a, b), seen in top.pairs.items():
        n = top.n[kind]
        if n < 20:
            continue
        na, nb = top.facts[(kind, a)], top.facts[(kind, b)]
        if na * nb / n >= PAIR_MIN_EXPECTED and seen <= PAIR_MAX_LIFT * na * nb / n and _too_rare_p(seen, na, nb, n) < PAIR_P:
            odd.add((kind, a, b))
    global_stats = {rail: _hist_stats(h) for rail, h in top.hist.items()}

    def amount_range(payee_digest, rail):
        """The range of ordinary amounts for this rail at this payee, as the reader can tell it."""
        st_ = _hist_stats(payee_digest.hist[rail]) if rail in payee_digest.hist else None
        if not st_ or st_[2] < min_local:
            st_ = global_stats.get(rail)
        if not st_ or st_[2] < min_local or st_[1] < 1e-9:
            return None
        med, mad, _ = st_
        return med - flag_z * 1.4826 * mad, med + flag_z * 1.4826 * mad

    def candidate(d, ranges):
        if any(d.facts[(kind, x)] for kind in d.n for x in rare):
            return True
        if any(d.pairs[p] for p in odd):
            return True
        for rail, h in d.hist.items():
            rng = ranges.get(rail)
            if rng and any((b + 1) * BIN <= rng[0] or b * BIN >= rng[1] for b in h):     # a whole bin lies outside the ordinary range
                return True
        return False

    flagged = set()
    surprise = {}                                           # v0.14: event -> [(reason, surprise)], surprise in powers of ten of unlikeliness
    total_events = sum(top.n.values())

    def judge(rec, ranges, payee_digest):
        """Why this record is odd, each reason with how unlikely it is (2 means about 1 in 100, 4 means 1 in 10,000)."""
        why = []
        for x in rec["facts"]:
            if x in rare:
                share = sum(top.facts[(k2, x)] for k2 in top.n) / top.keys[_key(x)]
                why.append(("rare:" + x, -math.log10(max(share, 1e-8))))
        fs = rec["facts"]
        for i, a in enumerate(fs):
            for b in fs[i + 1:]:
                if (rec["kind"], a, b) in odd:
                    n = top.n[rec["kind"]]
                    expected = top.facts[(rec["kind"], a)] * top.facts[(rec["kind"], b)] / n
                    why.append((f"pair:{a}+{b}", -math.log10(max(top.pairs[(rec['kind'], a, b)], 0.5) / expected)))
        rng = ranges.get(rec["rail"]) if rec["rail"] else None
        if rng and not (rng[0] < rec["log_amount"] < rng[1]):
            mid, half = (rng[0] + rng[1]) / 2, (rng[1] - rng[0]) / 2
            z = flag_z * abs(rec["log_amount"] - mid) / half
            why.append(("amount", min(8.0, -math.log10(max(math.erfc(z / math.sqrt(2)), 1e-8)))))
        return why

    for payee, tree in payee_trees.items():
        reads["digests"] += 1
        ranges = {rail: amount_range(tree[0], rail) for rail in tree[0].hist}
        if not candidate(tree[0], ranges):
            continue
        stack = [tree]
        while stack:
            d, kids, recs = stack.pop()
            if recs is not None:
                for r in recs:
                    reads["records"] += 1
                    why = judge(r, ranges, tree[0])
                    if why:
                        flagged.add(r["id"])
                        surprise[r["id"]] = why
            else:
                for k in kids:
                    reads["digests"] += 1
                    if candidate(k[0], ranges):
                        stack.append(k)
    return {"flagged": flagged, "surprise": surprise, "digests_read": reads["digests"], "records_read": reads["records"], "records": len(records), "payees": len(payee_trees)}


def triage(g, result, order: str = "surprise", rng=None) -> list:
    """Turn flagged events into a reading list for a reviewer: one entry per payee, most surprising first.

    order: "surprise" (the payee's single most surprising event, reasons added up within the event),
           "stake" (most flagged money first) or "random".
    Returns [(payee, score, flagged events)].
    """
    by_payee = defaultdict(list)
    for nid in result["flagged"]:
        by_payee[g.nodes[nid]["dept"]].append(nid)
    rows = []
    for payee, evs in by_payee.items():
        if order == "surprise":
            score = max(sum(w for _, w in result["surprise"][n]) for n in evs)
        elif order == "stake":
            score = sum(g.event[n]["amount"] for n in evs)
        else:
            score = rng.random()
        rows.append((payee, score, sorted(evs)))
    rows.sort(key=lambda r: (-r[1], r[0]))
    return rows


def triage_fused(g, result) -> list:
    """Reading order that adds a payee's rank by surprise to its rank by money at stake. No settings."""
    a = {p: i for i, (p, _, _) in enumerate(triage(g, result, "surprise"))}
    b = {p: i for i, (p, _, _) in enumerate(triage(g, result, "stake"))}
    rows = [(p, -(a[p] + b[p]), evs) for p, _, evs in triage(g, result, "surprise")]
    rows.sort(key=lambda r: (-r[1], a[r[0]]))
    return rows
