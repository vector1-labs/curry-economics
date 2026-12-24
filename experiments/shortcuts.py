"""Result 11: two more shortcuts tried. A summary tree (the Merkle-tree idea) and Dijkstra's shortest-path order.

summary tree   on the payment ledger. Records sit under digests that say how often each fact, pair of facts and
               amount range occurs. A reader goes top down and opens only groups whose digest holds a candidate.
               Findings are the same as reading every record; the question is how much less has to be read.
dijkstra       on the organization graph. Always look next at the node that is cheapest to reach from the entry
               points, which is where an intruder would get to first.

Run: python3 experiments/shortcuts.py
"""
import json, os, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from curryswarm.world import generate
from curryswarm.ledgergraph import ledger_to_graph, audit_score
from curryswarm.orggraph import make_rich_org
from curryswarm.amoeba import search, LearnedKnowledge
from curryswarm.digest import tree_reads

LEDGER_SEEDS = range(5000, 5030)
ORG_SEEDS = range(5100, 5130)
FRACTIONS = (0.10, 0.30, 0.50, 0.75, 1.00)


def main(out_path="results/shortcuts_v0.12.json"):
    out = {"summary_tree": {}, "dijkstra": {}}
    shares, money, flagged, true_share = {}, [], [], []
    for seed in LEDGER_SEEDS:
        g = ledger_to_graph(generate(seed))
        k = LearnedKnowledge(g)
        k.rare_facts = k.local_context = True
        for n in g.nodes:
            k.expand(n)
        ev, hits = set(), set()
        for f, _, _ in k.findings_detailed():
            hits |= f & g.planted
            for i in f:
                s_, d_ = g.edges[i][:2]
                ev.add(s_ if s_ in g.event else d_)
        money.append(audit_score(g, hits)["money_in_cases"])
        flagged.append(len(ev))
        true_share.append(sum(g.event[n]["truth"] != "legit" for n in ev) / len(ev))
        events = list(g.event)
        orders = {"time": {n: i for i, n in enumerate(events)},
                  "payee": {n: i for i, n in enumerate(sorted(events, key=lambda n: (g.nodes[n]["dept"], g.event[n]["t"])))}}
        for name, pos in orders.items():
            for b in (2, 4, 8, 16):
                r = tree_reads({pos[n] for n in ev}, len(events), b)
                shares.setdefault(f"{name}_b{b}", []).append(r["reads"] / len(events))
    out["summary_tree"] = {"worlds": len(money), "money_in_surfaced_cases": round(st.mean(money), 3), "flagged_events_mean": round(st.mean(flagged), 1),
                           "share_of_flagged_events_that_are_fraud": round(st.mean(true_share), 3),
                           "reads_as_share_of_records": {k_: {"mean": round(st.mean(v), 3), "sd": round(st.stdev(v), 3), "max": round(max(v), 3)} for k_, v in shares.items()}}
    print(f"summary tree on the ledger, {len(money)} worlds: findings identical to a full read "
          f"(fraud money in surfaced cases {st.mean(money)*100:.1f}%, {st.mean(flagged):.0f} events flagged per world)")
    for k_, v in shares.items():
        print(f"  ordered by {k_:10s} reads {st.mean(v)*100:5.1f}% of the records (sd {st.stdev(v)*100:.1f}, worst world {max(v)*100:.1f}%)")

    arms = (("uniform", dict(policy="uniform")), ("dijkstra", dict(policy="dijkstra", options=dict(infer=True))),
            ("forager", dict(policy="forager", options=dict(infer=True))))
    for layout in ("clustered", "scattered"):
        per = {a: [] for a, _ in arms}
        for s in ORG_SEEDS:
            g = make_rich_org(s, clustered=(layout == "clustered"))
            n = len(g.nodes)
            for a, kw in arms:
                per[a].append([r[1] / 30 for r in search(g, budget=n, seed=s, checkpoints=[int(n * f) for f in FRACTIONS], learned=True, **kw)])
        out["dijkstra"][layout] = {a: [round(st.mean(r[i] for r in per[a]), 3) for i in range(len(FRACTIONS))] for a, _ in arms}
        d = [x[2] - y[2] for x, y in zip(per["dijkstra"], per["uniform"])]
        out["dijkstra"][layout]["dijkstra_minus_uniform_at_50pct"] = {"mean": round(st.mean(d), 3), "se": round(st.stdev(d) / len(d) ** 0.5, 3)}
        print(f"organization, {layout}, {len(ORG_SEEDS)} graphs, share of 30 problems found at {FRACTIONS}")
        for a, _ in arms:
            print(f"  {a:9s}" + "".join(f"{x*100:6.0f}%" for x in out['dijkstra'][layout][a]))
        print(f"  dijkstra minus uniform at 50%: {st.mean(d)*100:+.1f} points (se {st.stdev(d)/len(d)**0.5*100:.1f})")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    json.dump(out, open(out_path, "w"), indent=1)
    return out


if __name__ == "__main__":
    main()
