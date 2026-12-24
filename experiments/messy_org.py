"""Result 7: a messy organization. Does the learner drown in harmless oddities, and does a reviewer's feedback fix it?

The organization of Result 6 gains things that look odd and are fine: 15 over-controlled access edges,
12 contractors who hold two junior roles, and two lab departments whose systems are linked cheaply on
purpose (about 30 edges). The 30 planted problems are unchanged. Every 25 looks, new findings go to a
reviewer who is assumed to be right. With feedback on, the swarm stops raising and stops feeding on a
kind of finding once the reviewer has called it harmless two or three times and never called it a problem.

Settings were fixed before the run. Run: python3 experiments/messy_org.py [clustered|scattered]
"""
import json, os, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from curryswarm.orggraph import make_rich_org
from curryswarm.amoeba import search

SEEDS = list(range(2000, 2050))
FRACTIONS = (0.10, 0.20, 0.30, 0.50, 0.75, 1.00)
ARMS = (("amoeba_feedback_on", dict(policy="amoeba", hindsight=True, feedback="on")),
        ("amoeba_feedback_off", dict(policy="amoeba", hindsight=True, feedback="off")),
        ("walker_feedback_on", dict(policy="walker", feedback="on")),
        ("uniform_feedback_on", dict(policy="uniform", feedback="on")),
        ("uniform_feedback_off", dict(policy="uniform", feedback="off")))


def run_layout(layout, out_dir="results"):
    per = {a: [] for a, _ in ARMS}
    for s in SEEDS:
        g = make_rich_org(s, clustered=(layout == "clustered"), messy=True)
        n = len(g.nodes)
        for a, kw in ARMS:
            rows = search(g, budget=n, seed=s, checkpoints=[int(n * f) for f in FRACTIONS], learned=True, **kw)
            per[a].append({"found": [r[1] for r in rows], "wasted": [r[2] for r in rows]})
    res = {"seeds": [SEEDS[0], SEEDS[-1]], "fractions": FRACTIONS}
    print(f"\n{layout}: mean of {len(SEEDS)} graphs. Each cell: share of 30 problems confirmed / harmless findings shown to the reviewer so far")
    print("  budget                " + "".join(f"{int(f*100):>12d}%" for f in FRACTIONS))
    for a, _ in ARMS:
        found = [st.mean(r["found"][i] for r in per[a]) / 30 for i in range(len(FRACTIONS))]
        wasted = [st.mean(r["wasted"][i] for r in per[a]) for i in range(len(FRACTIONS))]
        prec = [st.mean(r["found"][i] / max(1, r["found"][i] + r["wasted"][i]) for r in per[a]) for i in range(len(FRACTIONS))]
        res[a] = {"found_share": [round(x, 3) for x in found], "wasted_reviews": [round(x, 1) for x in wasted],
                  "share_of_reviews_that_were_problems": [round(x, 3) for x in prec]}
        print(f"  {a:22s}" + "".join(f"{f*100:7.0f}% /{w:4.1f}" for f, w in zip(found, wasted)))
    for x, y in (("amoeba_feedback_on", "amoeba_feedback_off"), ("amoeba_feedback_on", "walker_feedback_on"),
                 ("amoeba_feedback_on", "uniform_feedback_on"), ("uniform_feedback_on", "uniform_feedback_off")):
        for i, lab in ((2, "30pct"), (3, "50pct"), (5, "100pct")):
            d = [(a["found"][i] - b["found"][i]) / 30 for a, b in zip(per[x], per[y])]
            r = {"mean": round(st.mean(d), 3), "se": round(st.stdev(d) / len(d) ** 0.5, 3), "ahead": sum(v > 0 for v in d), "behind": sum(v < 0 for v in d)}
            res[f"{x}_minus_{y}_found_at_{lab}"] = r
            print(f"  {x} minus {y} at {lab}: {r['mean']*100:+.1f} points found (se {r['se']*100:.1f}), ahead {r['ahead']}, behind {r['behind']}")
    os.makedirs(out_dir, exist_ok=True)
    json.dump(res, open(os.path.join(out_dir, f"messy_org_v0.8_{layout}.json"), "w"), indent=1)
    return res


if __name__ == "__main__":
    for layout in (sys.argv[1:] or ["clustered", "scattered"]):
        run_layout(layout)
