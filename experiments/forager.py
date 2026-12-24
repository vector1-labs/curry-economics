"""Result 10: shortening the path. A forager that chooses each look by what it expects to learn.

Two changes to how the swarm reads a system, tested on the organization graphs of Result 6:

inference  a node that has not been looked at is still judged from the edges already revealed around it.
           One look at a role shows everyone who holds it, so a person who both requests and approves
           can be found without looking at the person.
forager    each look goes to the kind of node expected to teach the most: how many new edges a look at
           such a node reveals, how many findings such looks have produced, a bonus for kinds barely
           tried, and (optionally) trace. Within a kind the node is picked at random, so the picture of
           what is normal stays a fair sample.

Settings were fixed after a development check on seeds 100 to 105 and before this run.
Run: python3 experiments/forager.py [clustered|scattered|messy]
"""
import json, os, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from curryswarm.orggraph import make_rich_org, PROBLEM_TYPES
from curryswarm.amoeba import search

SEEDS = list(range(4000, 4100))
MESSY_SEEDS = list(range(4200, 4230))
FRACTIONS = (0.10, 0.20, 0.30, 0.40, 0.50, 0.75, 1.00)
ARMS = (("uniform", dict(policy="uniform")),
        ("uniform_infer", dict(policy="uniform", options=dict(infer=True))),
        ("amoeba_hindsight", dict(policy="amoeba", hindsight=True)),
        ("forager_no_trace", dict(policy="forager", trace_weight=0.0, options=dict(infer=True))),
        ("forager", dict(policy="forager", options=dict(infer=True))))
MESSY_ARMS = (("uniform_feedback_spot", dict(policy="uniform", feedback="on", options=dict(audit_every=5))),
              ("forager_feedback_spot", dict(policy="forager", feedback="on", options=dict(infer=True, audit_every=5))))


def looks_to_reach(rows_by_budget, n, share):
    """Smallest checkpoint fraction at which this share of the 30 problems was found."""
    for f, found in zip(FRACTIONS, rows_by_budget):
        if found >= share * 30:
            return f
    return None


def run(mode, out_dir="results"):
    messy = mode == "messy"
    arms, seeds = (MESSY_ARMS, MESSY_SEEDS) if messy else (ARMS, SEEDS)
    per = {a: [] for a, _ in arms}
    for s in seeds:
        g = make_rich_org(s, clustered=(mode != "scattered"), messy=messy)
        n = len(g.nodes)
        for a, kw in arms:
            rows = search(g, budget=n, seed=s, checkpoints=[int(n * f) for f in FRACTIONS], learned=True, **kw)
            per[a].append({"found": [r[1] for r in rows], "false": [r[2] for r in rows], "by_type_30": rows[2][3]})
    res = {"seeds": [seeds[0], seeds[-1]], "fractions": FRACTIONS, "layout": "clustered" if mode != "scattered" else "scattered", "messy": messy}
    print(f"\n{mode}: mean of {len(seeds)} graphs, share of 30 problems found by share of nodes looked at")
    print("  budget             " + "".join(f"{int(f*100):>6d}%" for f in FRACTIONS) + "   " + ("harmless findings read at 50% and 100%" if messy else "false findings at 30%"))
    for a, _ in arms:
        found = [st.mean(r["found"][i] for r in per[a]) / 30 for i in range(len(FRACTIONS))]
        false = [st.mean(r["false"][i] for r in per[a]) for i in range(len(FRACTIONS))]
        all_by = [r["found"].index(30) if 30 in r["found"] else None for r in per[a]]
        res[a] = {"found_share": [round(x, 3) for x in found], "false_findings": [round(x, 2) for x in false],
                  "by_type_at_30pct": {t: round(st.mean(r["by_type_30"].get(t, 0) for r in per[a]), 2) for t in PROBLEM_TYPES},
                  "graphs_with_everything_found_by_50pct": sum(r["found"][4] == 30 for r in per[a])}
        tail = f"{false[4]:.1f}, {false[6]:.1f}" if messy else f"{false[2]:.2f}"
        print(f"  {a:22s}" + "".join(f"{x*100:6.0f}%" for x in found) + "   " + tail + f"   all 30 by 50%: {res[a]['graphs_with_everything_found_by_50pct']} graphs")
    base = arms[-1][0]
    for other, _ in arms[:-1]:
        for i, lab in ((2, "30pct"), (4, "50pct")):
            d = [(x["found"][i] - y["found"][i]) / 30 for x, y in zip(per[base], per[other])]
            r = {"mean": round(st.mean(d), 3), "se": round(st.stdev(d) / len(d) ** 0.5, 3), "ahead": sum(v > 0 for v in d), "behind": sum(v < 0 for v in d)}
            res[f"{base}_minus_{other}_at_{lab}"] = r
            print(f"  {base} minus {other} at {lab}: {r['mean']*100:+.1f} points (se {r['se']*100:.1f}), ahead {r['ahead']}, behind {r['behind']}")
    os.makedirs(out_dir, exist_ok=True)
    json.dump(res, open(os.path.join(out_dir, f"forager_v0.11_{mode}.json"), "w"), indent=1)
    return res


if __name__ == "__main__":
    for mode in (sys.argv[1:] or ["clustered", "scattered", "messy"]):
        run(mode)
