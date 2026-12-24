"""Result 6: can a swarm that is not told what a problem looks like find three kinds of planted problem?

A richer made-up organization carries three kinds of planted problem: a cheap edge, a cheap route
through the gateway, and a person who both requests and approves. Searchers with learned food are
given no problem definitions. They learn what is normal from what they reveal and treat departures
as findings. The v0.6 searcher, which is told that a problem is a cheap edge, runs as a baseline.

Settings are the defaults in curryswarm/amoeba.py. Nothing was tuned on the reported seeds.

Run: python3 experiments/learned_food.py
"""
import json, os, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from curryswarm.orggraph import make_rich_org, PROBLEM_TYPES, PROBLEM_MIX
from curryswarm.amoeba import search

SEEDS = list(range(1000, 1100))     # two 20-graph pilots (seeds 500 to 519 and 600 to 619) disagreed, so the reported run uses 100
FRACTIONS = (0.05, 0.10, 0.20, 0.30, 0.50, 0.75, 1.00)
ARMS = (("amoeba_learned", "amoeba", dict(learned=True)), ("amoeba_hindsight", "amoeba", dict(learned=True, hindsight=True)),
        ("walker_learned", "walker", dict(learned=True)), ("bfs_learned", "bfs", dict(learned=True)),
        ("uniform_learned", "uniform", dict(learned=True)), ("amoeba_told", "amoeba", dict(learned=False)))
I30 = FRACTIONS.index(0.30)
I50 = FRACTIONS.index(0.50)


def main(out_path="results/learned_food_v0.7.json"):
    out = {"seeds": SEEDS, "fractions": FRACTIONS, "mix": PROBLEM_MIX, "layouts": {}}
    for layout in ("clustered", "scattered"):
        per = {a[0]: [] for a in ARMS}
        for s in SEEDS:
            g = make_rich_org(s, clustered=(layout == "clustered"))
            n, total = len(g.nodes), len(g.planted)
            cps = [int(n * f) for f in FRACTIONS]
            for name, policy, learned in ARMS:
                rows = search(g, policy, n, seed=s, checkpoints=cps, **learned)
                per[name].append({"recall": [r[1] / total for r in rows], "false": [r[2] for r in rows],
                                  "by_type_30": {t: rows[I30][3].get(t, 0) / PROBLEM_MIX[t] for t in PROBLEM_TYPES},
                                  "by_type_100": {t: rows[-1][3].get(t, 0) / PROBLEM_MIX[t] for t in PROBLEM_TYPES}})
        res = {}
        for name, _, _ in ARMS:
            runs = per[name]
            res[name] = {"recall_mean": [round(st.mean(r["recall"][i] for r in runs), 3) for i in range(len(FRACTIONS))],
                         "recall_sd": [round(st.stdev([r["recall"][i] for r in runs]), 3) for i in range(len(FRACTIONS))],
                         "false_findings_mean": [round(st.mean(r["false"][i] for r in runs), 2) for i in range(len(FRACTIONS))],
                         "by_type_at_30pct": {t: round(st.mean(r["by_type_30"][t] for r in runs), 3) for t in PROBLEM_TYPES},
                         "by_type_at_100pct": {t: round(st.mean(r["by_type_100"][t] for r in runs), 3) for t in PROBLEM_TYPES}}
        diffs = []
        for base in ("amoeba_learned", "amoeba_hindsight"):
            for other in ("amoeba_hindsight", "walker_learned", "bfs_learned", "uniform_learned", "amoeba_told"):
                if other == base or (base == "amoeba_hindsight" and other == "amoeba_told"):
                    continue
                for i, lab in ((I30, "30pct"), (I50, "50pct")):
                    d = [x["recall"][i] - y["recall"][i] for x, y in zip(per[base], per[other])]
                    r = {"mean": round(st.mean(d), 3), "se": round(st.stdev(d) / len(d) ** 0.5, 3),
                         "seeds_ahead": sum(x > 0 for x in d), "seeds_behind": sum(x < 0 for x in d)}
                    res[f"{base}_minus_{other}_at_{lab}"] = r
                    diffs.append((base, other, lab, r))
        out["layouts"][layout] = res
        print(f"\n{layout}: share of all 30 planted problems found, mean of {len(SEEDS)} graphs")
        print("  budget           " + "".join(f"{int(f*100):>6d}%" for f in FRACTIONS))
        for name, _, _ in ARMS:
            print(f"  {name:16s} " + "".join(f"{x*100:6.0f}%" for x in res[name]["recall_mean"]))
        print("  false findings per run at each budget")
        for name, _, _ in ARMS:
            print(f"  {name:16s} " + "".join(f"{x:7.2f}" for x in res[name]["false_findings_mean"]))
        print("  by type at 30% of budget (cheap edge, cheap path, conflict)")
        for name, _, _ in ARMS:
            print(f"  {name:16s} " + "  ".join(f"{res[name]['by_type_at_30pct'][t]*100:4.0f}%" for t in PROBLEM_TYPES)
                  + "    at 100%: " + "  ".join(f"{res[name]['by_type_at_100pct'][t]*100:4.0f}%" for t in PROBLEM_TYPES))
        for base, other, lab, r in diffs:
            print(f"  {base} minus {other:16s} at {lab}: {r['mean']*100:+.1f} points (se {r['se']*100:.1f}), ahead {r['seeds_ahead']}, behind {r['seeds_behind']}")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    json.dump(out, open(out_path, "w"), indent=1)
    return out


if __name__ == "__main__":
    main()
