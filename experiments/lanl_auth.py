"""Result 14: first test on real data. LANL logins with labeled red-team intrusions.

Data: A. D. Kent, "Comprehensive, Multi-Source Cyber-Security Events", Los Alamos National Laboratory, 2015,
doi:10.17021/1179829 (public domain). The files are not part of this repository. Logins between two different
computers on days 1 to 35 were cut from auth.txt.gz with lanl_slice.py and folded into one row per
(day, user, source, destination, kind of login).

Unit: a route-day, meaning one account using one source computer to reach one destination computer on one day.
No labels are used to learn anything. Each day is scored using only earlier days as the picture of normal.

Score of a route-day, in the engine's terms:
  surprise  the sum, over its facts, of how rare each fact is among that day's route-days (2 = 1 in 100).
            Facts: the route is new (source to destination never seen before), the account is new on this
            destination, the account is new on this source, the account is new altogether, and each kind
            of login it used.
  trace     how much surprise sits on the same node the same day. With trace on the source, a route gains
            from other surprising routes leaving the same computer. This is the swarm's gathering.

Settings are chosen on days 2 to 8 only (50 labeled events) and frozen. Days 9 to 35 are the test.

Run: python3 experiments/lanl_auth.py /path/to/folder/with/the/five/slices
"""
import collections, csv, gzip, json, math, os, random, statistics as st, sys

FILES = ["lanl_remote_d01-07.csv.gz", "lanl_remote_d08-14.csv.gz", "lanl_remote_d15-21.csv.gz", "lanl_remote_d22-28.csv.gz", "lanl_remote_d29-35.csv.gz"]
DEV_DAYS = range(2, 9)
TEST_DAYS = range(9, 36)
KS = (10, 100, 1000)
CONFIGS = [(thr, trace) for thr in (0.01, 0.05, 1.0) for trace in ("none", "source", "all")]


def days(folder):
    """Yield (day, {(user, src, dst): set of facts about the logins}) in time order."""
    day, routes = None, None
    for f in FILES:
        with gzip.open(os.path.join(folder, f), "rt") as fh:
            r = csv.reader(fh)
            next(r)
            for d, user, same, s, t, at, lt, ori, suc, n, first in r:
                d = int(d)
                if d != day:
                    if routes is not None:
                        yield day, routes
                    day, routes = d, collections.defaultdict(set)
                facts = routes[(user, s, t)]
                facts.add("auth:" + at)
                facts.add("logon:" + lt)
                facts.add("step:" + ori)
                if suc != "Success":
                    facts.add("failed")
                if same != "1":
                    facts.add("as_other_account")
    if routes is not None:
        yield day, routes


def score_day(routes, seen):
    """Return {config: {route: score}} plus baseline scores, using only what earlier days showed."""
    n = len(routes)
    facts_of = {}
    rate = collections.Counter()
    for (u, s, t), facts in routes.items():
        fs = set(facts)
        if (s, t) not in seen["st"]:
            fs.add("new_route")
        if (u, t) not in seen["ut"]:
            fs.add("account_new_on_destination")
        if (u, s) not in seen["us"]:
            fs.add("account_new_on_source")
        if u not in seen["u"]:
            fs.add("new_account")
        facts_of[(u, s, t)] = fs
        rate.update(fs)
    surprisal = {f: -math.log10(c / n) for f, c in rate.items()}
    out = {}
    for thr in (0.01, 0.05, 1.0):
        keep = {f for f, c in rate.items() if c / n <= thr}
        base = {k: sum(surprisal[f] for f in fs if f in keep) for k, fs in facts_of.items()}
        tr = {"u": collections.Counter(), "s": collections.Counter(), "t": collections.Counter()}
        for (u, s, t), v in base.items():
            if v > 0:
                tr["u"][u] += v
                tr["s"][s] += v
                tr["t"][t] += v
        out[(thr, "none")] = base
        out[(thr, "source")] = {k: v + math.log10(1.0 + tr["s"][k[1]] - v) for k, v in base.items()}
        out[(thr, "all")] = {k: v + math.log10(1.0 + tr["u"][k[0]] - v) + math.log10(1.0 + tr["s"][k[1]] - v) + math.log10(1.0 + tr["t"][k[2]] - v)
                             for k, v in base.items()}
    new_dst = collections.Counter(s for (u, s, t), fs in facts_of.items() if "new_route" in fs)
    out["baseline_new_route"] = {k: float("new_route" in fs) for k, fs in facts_of.items()}
    out["baseline_fan_out"] = {k: float(new_dst[k[1]]) for k in facts_of}
    return out


def ranks_of(scores, targets, rng):
    """Rank (1 = top) of each target route, ties broken at random."""
    order = sorted(scores, key=lambda k: (-scores[k], rng.random()))
    pos = {k: i + 1 for i, k in enumerate(order)}
    return [pos[k] for k in targets if k in pos]


def main(folder, out_path="results/lanl_auth_v0.15.json"):
    red = collections.defaultdict(set)
    for line in gzip.open(os.path.join(folder, "redteam.txt.gz"), "rt"):
        if line.strip():
            t, u, s, d = line.strip().split(",")
            red[(int(t) - 1) // 86400 + 1].add((u, s, d))
    seen = {"st": set(), "ut": set(), "us": set(), "u": set()}
    rng = random.Random(0)
    ranks = collections.defaultdict(lambda: collections.defaultdict(list))   # method -> day -> ranks of red-team routes
    sizes, present, source_rank = {}, {}, {}
    for day, routes in days(folder):
        if day >= 2:
            scored = score_day(routes, seen)
            targets = [k for k in red.get(day, ()) if k in routes]
            sizes[day], present[day] = len(routes), len(targets)
            for method, sc in scored.items():
                ranks[method][day] = ranks_of(sc, targets, rng)
            ranks["random"][day] = [rng.randrange(len(routes)) + 1 for _ in targets]
            # how high does each source computer rank, by its best route, under the plain and the trace settings
            for method in ((0.05, "none"), (0.05, "source")):
                best = collections.defaultdict(float)
                for (u, s, t), v in scored[method].items():
                    if v > best[s]:
                        best[s] = v
                order = sorted(best, key=lambda c: -best[c])
                red_sources = {k[1] for k in targets}
                source_rank.setdefault(str(method), {})[day] = {c: order.index(c) + 1 for c in red_sources}
        for (u, s, t) in routes:
            seen["st"].add((s, t)); seen["ut"].add((u, t)); seen["us"].add((u, s)); seen["u"].add(u)
        print(f"day {day}: {len(routes):,} route-days, {len(red.get(day, ()))} red-team routes", flush=True)

    def summary(method, which):
        rs = [r for d in which for r in ranks[method].get(d, [])]
        total = sum(present.get(d, 0) for d in which)
        out = {"red_team_routes": total}
        for k in KS:
            out[f"found_in_daily_top_{k}"] = round(sum(r <= k for r in rs) / total, 4) if total else None
        out["median_rank"] = st.median(rs) if rs else None
        out["mean_reciprocal_rank"] = round(st.mean(1.0 / r for r in rs), 4) if rs else None
        return out

    dev = {str(c): summary(c, DEV_DAYS) for c in CONFIGS}
    chosen = max(CONFIGS, key=lambda c: (dev[str(c)]["found_in_daily_top_100"], dev[str(c)]["mean_reciprocal_rank"]))
    methods = [chosen, (chosen[0], "none"), "baseline_fan_out", "baseline_new_route", "random"]
    res = {"route_days_per_day_mean": round(st.mean(sizes.values())), "test_days": [TEST_DAYS[0], TEST_DAYS[-1]],
           "red_team_routes_in_test": sum(present.get(d, 0) for d in TEST_DAYS), "red_team_routes_in_dev": sum(present.get(d, 0) for d in DEV_DAYS),
           "dev": dev, "chosen_on_dev": list(chosen), "test": {str(m): summary(m, TEST_DAYS) for m in methods},
           "test_all_configs_for_the_record": {str(c): summary(c, TEST_DAYS) for c in CONFIGS},
           "source_computer_rank_by_day": source_rank,
           "per_day_test": {d: {"route_days": sizes[d], "red": present[d], "chosen_top100": sum(r <= 100 for r in ranks[chosen][d]),
                                "plain_top100": sum(r <= 100 for r in ranks[(chosen[0], 'none')][d])} for d in TEST_DAYS if present.get(d)}}
    print("\nchosen on days 2 to 8:", chosen)
    for m in methods:
        print(f"  test {str(m):28s}", res["test"][str(m)])
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    json.dump(res, open(out_path, "w"), indent=1)
    return res


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/data/lanl")
