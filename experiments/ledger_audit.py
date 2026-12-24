"""Result 8: the payment ledger drawn as a graph and audited by the learning swarm, with no fraud rules.

The made-up company's 135 days of ledger (about 6,400 events) become a graph: every event is a node tied
to its payee and its requester. The swarm learns what is normal and raises what is not. A reviewer, assumed
right, sees the findings. This is an audit after the fact, so the measure is how much of the fraud money sits
in cases the swarm surfaced, and how many harmless findings the reviewer had to read to get there.

Settings fixed before the run. Run: python3 experiments/ledger_audit.py [first_seed last_seed]
"""
import json, os, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from curryswarm.world import generate
from curryswarm.ledgergraph import ledger_to_graph, audit_score
from curryswarm.amoeba import search

FRACTIONS = (0.10, 0.30, 0.50, 1.00)
OPTIONS = dict(rare_facts=True, local_context=True)
ARMS = (("amoeba_feedback_on", dict(policy="amoeba", hindsight=True, review_every=10, feedback="on")),
        ("uniform_feedback_on", dict(policy="uniform", feedback="on")),
        ("uniform_feedback_off", dict(policy="uniform", feedback="off")))


def run(first=3000, last=3029, out_dir="results"):
    runs = []
    for seed in range(first, last + 1):
        g = ledger_to_graph(generate(seed))
        n = len(g.nodes)
        row = {"seed": seed}
        for name, kw in ARMS:
            rows = search(g, budget=n, seed=seed, checkpoints=[int(n * f) for f in FRACTIONS], learned=True, show_every=200,
                          options=OPTIONS, extra=lambda k: audit_score(g, k.hits), **kw)
            row[name] = [{"wasted": r[2], **r[4]} for r in rows]
        runs.append(row)
        print(seed, {a: (round(row[a][-1]["money_in_cases"], 2), row[a][-1]["wasted"]) for a, _ in ARMS}, flush=True)
    os.makedirs(out_dir, exist_ok=True)
    json.dump({"fractions": FRACTIONS, "runs": runs}, open(os.path.join(out_dir, f"ledger_audit_v0.9_seeds{first}-{last}.json"), "w"))
    return runs


def summarise(runs):
    out = {}
    for name, _ in ARMS:
        out[name] = {}
        for i, f in enumerate(FRACTIONS):
            cell = [r[name][i] for r in runs]
            scn = sorted(cell[0]["cases_by_scenario"])
            out[name][f"{int(f*100)}pct"] = {
                "money_in_cases": round(st.mean(c["money_in_cases"] for c in cell), 3), "money_in_cases_sd": round(st.stdev([c["money_in_cases"] for c in cell]), 3),
                "money_flagged": round(st.mean(c["money_flagged"] for c in cell), 3), "cases_found": round(st.mean(c["cases_found"] for c in cell), 3),
                "wasted_reviews": round(st.mean(c["wasted"] for c in cell), 1),
                "cases_by_scenario": {s: round(st.mean(c["cases_by_scenario"][s] for c in cell), 2) for s in scn}}
    for i, f in enumerate(FRACTIONS):
        d = [r["amoeba_feedback_on"][i]["money_in_cases"] - r["uniform_feedback_on"][i]["money_in_cases"] for r in runs]
        out[f"amoeba_minus_uniform_money_in_cases_at_{int(f*100)}pct"] = {"mean": round(st.mean(d), 3), "se": round(st.stdev(d) / len(d) ** 0.5, 3),
                                                                           "ahead": sum(x > 0 for x in d), "behind": sum(x < 0 for x in d)}
    return out


if __name__ == "__main__":
    a = [int(x) for x in sys.argv[1:3]] or [3000, 3029]
    print(json.dumps(summarise(run(*a)), indent=1))
