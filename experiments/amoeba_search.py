"""Result 5: do amoebas (reinforce and decay) find planted weaknesses faster than plain search?

Four search policies get the same budget, the same entry nodes and the same detector on a made-up
organization graph. Two layouts: weaknesses clustered in three sloppy departments, or scattered.
The amoeba settings are the defaults in curryswarm/amoeba.py and were not tuned on these seeds.

Run: python3 experiments/amoeba_search.py
"""
import json, statistics as st, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from curryswarm.orggraph import make_org
from curryswarm.amoeba import search

SEEDS = list(range(300, 320))
POLICIES = ("amoeba", "walker", "bfs", "uniform")
FRACTIONS = (0.05, 0.10, 0.20, 0.30, 0.50, 0.75, 1.00)


def main():
    out = {"seeds": SEEDS, "fractions": FRACTIONS, "layouts": {}}
    for layout in ("clustered", "scattered"):
        per = {p: [] for p in POLICIES}
        for s in SEEDS:
            g = make_org(s, clustered=(layout == "clustered"))
            n, total = len(g.nodes), len(g.planted)
            cps = [int(n * f) for f in FRACTIONS]
            for p in POLICIES:
                rows = search(g, p, n, seed=s, checkpoints=cps)
                per[p].append({"recall": [r[1] / total for r in rows], "false": [r[2] for r in rows]})
        res = {}
        for p in POLICIES:
            rec = [[run["recall"][i] for run in per[p]] for i in range(len(FRACTIONS))]
            auc = [st.mean(run["recall"]) for run in per[p]]
            res[p] = {"recall_mean": [round(st.mean(x), 3) for x in rec], "recall_sd": [round(st.stdev(x), 3) for x in rec],
                      "mean_recall_over_checkpoints": round(st.mean(auc), 3),
                      "false_flags_mean": [round(st.mean(run["false"][i] for run in per[p]), 2) for i in range(len(FRACTIONS))]}
        for other in ("walker", "bfs", "uniform"):      # paired differences at 30 percent of budget, per seed
            i = FRACTIONS.index(0.30)
            d = [a["recall"][i] - b["recall"][i] for a, b in zip(per["amoeba"], per[other])]
            res[f"amoeba_minus_{other}_at_30pct"] = {"mean": round(st.mean(d), 3), "sd": round(st.stdev(d), 3),
                                                     "se": round(st.stdev(d) / len(d) ** 0.5, 3),
                                                     "seeds_amoeba_ahead": sum(x > 0 for x in d), "seeds_behind": sum(x < 0 for x in d)}
        out["layouts"][layout] = res
        print(f"\n{layout}: share of planted weaknesses found, mean of {len(SEEDS)} seeds")
        print("  budget    " + "".join(f"{int(f*100):>6d}%" for f in FRACTIONS))
        for p in POLICIES:
            print(f"  {p:9s} " + "".join(f"{x*100:6.0f}%" for x in res[p]["recall_mean"]))
        for other in ("walker", "bfs", "uniform"):
            r = res[f"amoeba_minus_{other}_at_30pct"]
            print(f"  amoeba minus {other:7s} at 30%: {r['mean']*100:+.1f} points (se {r['se']*100:.1f}), ahead on {r['seeds_amoeba_ahead']}, behind on {r['seeds_behind']}")
    os.makedirs("results", exist_ok=True)
    json.dump(out, open("results/amoeba_search_v0.6.json", "w"), indent=1)


if __name__ == "__main__":
    main()
