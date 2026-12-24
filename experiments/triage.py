"""Result 13: triage. The same findings, read in order of surprise, reach most of the money in the first few reviews.

Result 12 left a reviewer with about 112 flagged events per ledger, 18.6 of them fraud. Nothing is removed here.
Flagged events are grouped by payee and the payees are put in a reading order. Each reason an event was flagged
has a surprise (2 means about 1 in 100, 4 means 1 in 10,000). An event's surprise is the sum over its reasons,
and a payee is ranked by its most surprising event.

Run: python3 experiments/triage.py
"""
import json, os, random, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from curryswarm.world import generate
from curryswarm.ledgergraph import ledger_to_graph
from curryswarm.digest import audit_with_digests, triage, triage_fused

SEEDS = range(7000, 7030)
KS = (5, 10, 20, 30)


def curve(g, rows):
    """After each review: (share of all fraud money in confirmed cases, harmless payees read so far)."""
    total = sum(v["amount"] for v in g.event.values() if v["truth"] != "legit")
    case_money = {}
    for v in g.event.values():
        if v["truth"] != "legit":
            case_money[v["case"]] = case_money.get(v["case"], 0.0) + v["amount"]
    found, harmless, out = set(), 0, []
    for payee, _, evs in rows:
        cases = {g.event[n]["case"] for n in evs if g.event[n]["truth"] != "legit"}
        found |= cases
        harmless += not cases
        out.append((sum(case_money[c] for c in found) / total, harmless))
    return out


def main(out_path="results/triage_v0.14.json"):
    per = {o: [] for o in ("surprise", "stake", "fused", "random")}
    n_payees, attainable = [], []
    for seed in SEEDS:
        g = ledger_to_graph(generate(seed))
        r = audit_with_digests(g)
        orders = {"surprise": [curve(g, triage(g, r, "surprise"))], "stake": [curve(g, triage(g, r, "stake"))], "fused": [curve(g, triage_fused(g, r))],
                  "random": [curve(g, triage(g, r, "random", random.Random(seed * 100 + j))) for j in range(20)]}
        n_payees.append(len(orders["surprise"][0]))
        attainable.append(orders["surprise"][0][-1][0])
        for o, curves in orders.items():
            row = {}
            for k in KS:
                row[f"money_at_{k}"] = st.mean(c[min(k, len(c)) - 1][0] for c in curves)
                row[f"harmless_at_{k}"] = st.mean(c[min(k, len(c)) - 1][1] for c in curves)
            row["reviews_to_90pct_of_attainable"] = st.mean(next(i + 1 for i, x in enumerate(c) if x[0] >= 0.9 * c[-1][0] - 1e-12) for c in curves)
            per[o].append(row)
    out = {"worlds": len(n_payees), "payees_flagged_mean": round(st.mean(n_payees), 1), "money_if_all_read": round(st.mean(attainable), 3)}
    print(f"{len(n_payees)} worlds, {out['payees_flagged_mean']} payees flagged per world, {out['money_if_all_read']*100:.1f}% of fraud money if all are read")
    for o, rows in per.items():
        out[o] = {key: round(st.mean(r[key] for r in rows), 3) for key in rows[0]}
        out[o]["reviews_to_90pct_sd"] = round(st.stdev([r["reviews_to_90pct_of_attainable"] for r in rows]), 1)
        print(f"  {o:9s} " + "  ".join(f"after {k}: {out[o][f'money_at_{k}']*100:4.1f}% ({out[o][f'harmless_at_{k}']:.1f} harmless)" for k in KS)
              + f"   reviews to reach 90% of what is attainable: {out[o]['reviews_to_90pct_of_attainable']:.1f}")
    d = [a["money_at_10"] - b["money_at_10"] for a, b in zip(per["surprise"], per["random"])]
    out["surprise_minus_random_at_10"] = {"mean": round(st.mean(d), 3), "se": round(st.stdev(d) / len(d) ** 0.5, 3), "worlds_ahead": sum(x > 0 for x in d)}
    d = [a["money_at_10"] - b["money_at_10"] for a, b in zip(per["fused"], per["surprise"])]
    out["fused_minus_surprise_at_10"] = {"mean": round(st.mean(d), 3), "se": round(st.stdev(d) / len(d) ** 0.5, 3), "worlds_ahead": sum(x > 0 for x in d)}
    print("  surprise minus random after 10:", out["surprise_minus_random_at_10"], " fused minus surprise after 10:", out["fused_minus_surprise_at_10"])
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    json.dump(out, open(out_path, "w"), indent=1)
    return out


if __name__ == "__main__":
    main()
