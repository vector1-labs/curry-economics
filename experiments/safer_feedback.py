"""Result 9: two safeguards on reviewer feedback, tested on the ledger audit and on the messy organization.

spot check   every fifth finding of a suppressed kind goes to the reviewer anyway. One confirmed problem
             lifts the suppression and everything of that kind held back so far is shown.
stake guard  a finding of a suppressed kind is shown anyway when more money is at stake than in anything
             of that kind the reviewer has waved through. Only applies where the graph records a stake.

Settings fixed before the run (spot check rate 1 in 5). Uniform scan throughout, so the comparison is
about feedback alone. Run: python3 experiments/safer_feedback.py
"""
import json, os, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from curryswarm.world import generate
from curryswarm.ledgergraph import ledger_to_graph, audit_score
from curryswarm.orggraph import make_rich_org
from curryswarm.amoeba import search

LEDGER_SEEDS = range(3100, 3130)
ORG_SEEDS = range(2100, 2130)
ARMS = (("feedback_off", "off", {}), ("feedback_on", "on", {}), ("on_spot_check", "on", dict(audit_every=5)),
        ("on_stake_guard", "on", dict(stake_guard=True)), ("on_both", "on", dict(audit_every=5, stake_guard=True)))


def main(out_path="results/safer_feedback_v0.10.json"):
    out = {"ledger": {}, "org": {}}
    per = {a: [] for a, _, _ in ARMS}
    for seed in LEDGER_SEEDS:
        g = ledger_to_graph(generate(seed))
        n = len(g.nodes)
        for a, fb, opt in ARMS:
            rows = search(g, "uniform", n, seed=seed, learned=True, feedback=fb, show_every=200,
                          options=dict(rare_facts=True, local_context=True, **opt), extra=lambda k: audit_score(g, k.hits))
            per[a].append((rows[-1][4]["money_in_cases"], rows[-1][2], rows[-1][4]["cases_by_scenario"]))
    print(f"ledger audit, whole ledger read, {len(LEDGER_SEEDS)} worlds")
    for a, _, _ in ARMS:
        m = [x[0] for x in per[a]]
        scn = sorted(per[a][0][2])
        out["ledger"][a] = {"money_in_cases": round(st.mean(m), 3), "sd": round(st.stdev(m), 3), "worst_world": round(min(m), 3),
                            "worlds_below_40pct": sum(v < 0.4 for v in m), "harmless_reviews": round(st.mean(x[1] for x in per[a]), 1),
                            "cases_by_scenario": {s: round(st.mean(x[2][s] for x in per[a]), 2) for s in scn}}
        r = out["ledger"][a]
        print(f"  {a:15s} money in surfaced cases {r['money_in_cases']*100:5.1f}% (sd {r['sd']*100:4.1f}, worst {r['worst_world']*100:4.1f}%, below 40%: {r['worlds_below_40pct']})"
              f"  harmless reviews {r['harmless_reviews']:6.1f}  {r['cases_by_scenario']}")
    for layout in ("clustered", "scattered"):
        per = {a: [] for a, _, _ in ARMS[:3]}
        for seed in ORG_SEEDS:
            g = make_rich_org(seed, clustered=(layout == "clustered"), messy=True)
            n = len(g.nodes)
            for a, fb, opt in ARMS[:3]:
                rows = search(g, "uniform", n, seed=seed, learned=True, feedback=fb, options=opt)
                per[a].append((rows[-1][1] / 30, rows[-1][2]))
        out["org"][layout] = {a: {"problems_found": round(st.mean(x[0] for x in per[a]), 3), "worst_graph": round(min(x[0] for x in per[a]), 3),
                                  "harmless_reviews": round(st.mean(x[1] for x in per[a]), 1)} for a in per}
        print(f"messy organization, {layout}, whole graph read, {len(ORG_SEEDS)} graphs")
        for a, r in out["org"][layout].items():
            print(f"  {a:15s} problems found {r['problems_found']*100:5.1f}% (worst {r['worst_graph']*100:5.1f}%)  harmless reviews {r['harmless_reviews']:5.1f}")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    json.dump(out, open(out_path, "w"), indent=1)
    return out


if __name__ == "__main__":
    main()
