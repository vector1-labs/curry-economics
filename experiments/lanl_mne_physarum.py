"""Result 18: MNE-Physarum on the real LANL logins. One run, design frozen.

The method (curryswarm/mnephys.py) and every setting in it were fixed in simulation (Results 17) and nothing
was fitted on this data. Nothing is chosen here either: there is one configuration and one run. The only
choice is the burn-in, set to one day before running because the red team starts on day 2.

What is not clean: the design was thought up after seeing how the red team behaved in this same data
(Results 14 to 16). So this is a frozen method on data its designers had seen, which is stronger evidence
than Results 14 to 16 and weaker than a dataset nobody had looked at.

The reviewer reads the ten highest-ranked computers each day and clears those with no labeled red-team event.
The labels are known to cover only part of the red team's activity, so some cleared computers may not be innocent.

Run: python3 experiments/lanl_mne_physarum.py /path/to/folder/with/the/five/slices
"""
import collections, gzip, json, os, random, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from curryswarm.mnephys import MnePhysarum
from lanl_auth import days

KS = (10, 50, 100)
NAMES = ("mne_physarum_gated_reviewed", "mne_physarum_gated_no_reviewer", "mne_physarum_ungated", "count_most_accounts", "count_most_new_routes")


def main(folder, out_path="results/lanl_mne_physarum_v0.19.json"):
    red_src, red_routes = collections.defaultdict(set), collections.defaultdict(set)
    for line in gzip.open(os.path.join(folder, "redteam.txt.gz"), "rt"):
        if line.strip():
            t, u, s, d = line.strip().split(",")
            day = (int(t) - 1) // 86400 + 1
            red_src[day].add(s)
            red_routes[day].add((u, s, d))
    models = {"mne_physarum_gated_reviewed": MnePhysarum(gated=True, burn_in=1), "mne_physarum_gated_no_reviewer": MnePhysarum(gated=True, burn_in=1),
              "mne_physarum_ungated": MnePhysarum(gated=False, burn_in=1)}
    rng, seen = random.Random(0), set()
    rows, main_rank, cleared_count = [], collections.defaultdict(dict), 0
    for day, routes in days(folder):
        scored = {name: m.score(routes, day) for name, m in models.items()}
        accounts, newr = collections.defaultdict(set), collections.Counter()
        for (u, s, t) in routes:
            accounts[s].add(u)
            if (s, t) not in seen:
                newr[s] += 1
        scored["count_most_accounts"] = {s: float(len(v)) for s, v in accounts.items()}
        scored["count_most_new_routes"] = {s: float(newr[s]) for s in accounts}
        red_today = {r for r in red_routes.get(day, ()) if r in routes}
        order = {name: sorted(sc, key=lambda s: (-sc[s], rng.random())) for name, sc in scored.items()}
        if day >= 2:
            for name in NAMES:
                pos = {s: i + 1 for i, s in enumerate(order[name])}
                for s in red_src.get(day, ()):
                    if s in pos:
                        rows.append({"method": name, "day": day, "rank": pos[s], "routes": sum(1 for r in red_today if r[1] == s), "source": s})
                        if s == "C17693":
                            main_rank[name][day] = pos[s]
        top10 = order["mne_physarum_gated_reviewed"][:10]
        cleared = {s for s in top10 if s not in red_src.get(day, ())}
        cleared_count += len(cleared)
        models["mne_physarum_gated_reviewed"].learn(cleared=cleared)
        models["mne_physarum_gated_no_reviewer"].learn()
        models["mne_physarum_ungated"].learn()
        for (u, s, t) in routes:
            seen.add((s, t))
        print(f"day {day}: {len(accounts):,} sources", flush=True)

    def summary(name, which):
        rs = [r for r in rows if r["method"] == name and r["day"] in which]
        total_routes = sum(r["routes"] for r in rs)
        out = {"red_source_days": len(rs), "median_rank": st.median(r["rank"] for r in rs)}
        for k in KS:
            out[f"in_daily_top_{k}"] = round(sum(r["rank"] <= k for r in rs) / len(rs), 3)
            out[f"red_routes_on_top_{k}"] = round(sum(r["routes"] for r in rs if r["rank"] <= k) / total_routes, 3)
        quiet = [r for r in rs if r["routes"] <= 5]
        out["quiet_source_days"] = len(quiet)
        out["quiet_in_top_10"] = round(sum(r["rank"] <= 10 for r in quiet) / len(quiet), 3) if quiet else None
        out["quiet_in_top_50"] = round(sum(r["rank"] <= 50 for r in quiet) / len(quiet), 3) if quiet else None
        return out

    res = {"days_11_to_35": {n: summary(n, range(11, 36)) for n in NAMES}, "days_2_to_35": {n: summary(n, range(2, 36)) for n in NAMES},
           "main_red_computer_rank_by_day": {n: main_rank[n] for n in NAMES}, "computers_cleared_by_reviewer": cleared_count}
    for span in ("days_11_to_35", "days_2_to_35"):
        print("\n" + span)
        for n in NAMES:
            print(f"  {n:32s}", res[span][n])
    for n in NAMES:
        print(f"  main red-team computer, rank by day, {n}:", res["main_red_computer_rank_by_day"][n])
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    json.dump(res, open(out_path, "w"), indent=1)
    return res


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/data/lanl")
