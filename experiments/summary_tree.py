"""Result 12: the summary tree built for real. Does a reader who only sees digests find what a full read finds?

Result 11 counted reads on the assumption that a digest tells the reader exactly whether a group holds a
candidate. Here the digests are built (fact counts, pair counts, amount histograms), the reader works from
them alone, and its findings are compared with a full read of the same ledger.

Run: python3 experiments/summary_tree.py
"""
import json, os, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from curryswarm.world import generate
from curryswarm.ledgergraph import ledger_to_graph, audit_score
from curryswarm.amoeba import LearnedKnowledge
from curryswarm.digest import audit_with_digests

SEEDS = range(6000, 6030)


def main(out_path="results/summary_tree_v0.13.json"):
    rows = []
    for seed in SEEDS:
        g = ledger_to_graph(generate(seed))
        k = LearnedKnowledge(g)
        k.rare_facts = k.local_context = True
        for n in g.nodes:
            k.expand(n)
        full, hits_full = set(), set()
        for f, c, _ in k.findings_detailed():
            hits_full |= f & g.planted
            if c[0] == "edge" or c[1] in ("payment", "bank_change", "onboard"):
                for i in f:
                    s_, d_ = g.edges[i][:2]
                    full.add(s_ if s_ in g.event else d_)
        fraud = {n for n, v in g.event.items() if v["truth"] != "legit"}
        row = {"seed": seed, "full_money": audit_score(g, hits_full)["money_in_cases"], "full_flagged": len(full), "full_fraud_flagged": len(full & fraud)}
        for b in (2, 4, 8):
            r = audit_with_digests(g, branching=b)
            hits = {i for n in r["flagged"] for i in g.incident[n] if i in g.planted}
            row[f"b{b}"] = {"reads_share": (r["digests_read"] + r["records_read"]) / r["records"], "records_share": r["records_read"] / r["records"],
                            "money": audit_score(g, hits)["money_in_cases"], "flagged": len(r["flagged"]), "fraud_flagged": len(r["flagged"] & fraud),
                            "in_both": len(r["flagged"] & full)}
        rows.append(row)
    m = lambda xs: round(st.mean(xs), 3)
    out = {"worlds": len(rows), "full_read": {"money_in_cases": m([r["full_money"] for r in rows]), "events_flagged": m([r["full_flagged"] for r in rows]),
                                              "fraud_events_flagged": m([r["full_fraud_flagged"] for r in rows])}}
    print(f"{len(rows)} worlds. Full read: fraud money in surfaced cases {out['full_read']['money_in_cases']*100:.1f}%, "
          f"{out['full_read']['events_flagged']:.0f} events flagged, {out['full_read']['fraud_events_flagged']:.1f} of them fraud")
    for b in (2, 4, 8):
        key = f"b{b}"
        d = [r[key]["money"] - r["full_money"] for r in rows]
        out[key] = {"reads_share": m([r[key]["reads_share"] for r in rows]), "reads_share_max": round(max(r[key]["reads_share"] for r in rows), 3),
                    "records_opened_share": m([r[key]["records_share"] for r in rows]), "money_in_cases": m([r[key]["money"] for r in rows]),
                    "money_minus_full": {"mean": m(d), "se": round(st.stdev(d) / len(d) ** 0.5, 3), "worlds_lower": sum(x < -1e-9 for x in d), "worlds_higher": sum(x > 1e-9 for x in d)},
                    "events_flagged": m([r[key]["flagged"] for r in rows]), "fraud_events_flagged": m([r[key]["fraud_flagged"] for r in rows]),
                    "flagged_by_both": m([r[key]["in_both"] for r in rows])}
        o = out[key]
        print(f"  {b} per group: reads {o['reads_share']*100:.1f}% of a full read (worst {o['reads_share_max']*100:.1f}%, records opened {o['records_opened_share']*100:.1f}%), "
              f"money {o['money_in_cases']*100:.1f}% ({o['money_minus_full']['mean']*100:+.1f} points, lower in {o['money_minus_full']['worlds_lower']} worlds, higher in {o['money_minus_full']['worlds_higher']}), "
              f"{o['events_flagged']:.0f} flagged, {o['fraud_events_flagged']:.1f} fraud, {o['flagged_by_both']:.0f} in common with the full read")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    json.dump({"summary": out, "rows": rows}, open(out_path, "w"), indent=1)
    return out


if __name__ == "__main__":
    main()
