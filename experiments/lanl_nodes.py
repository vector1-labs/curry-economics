"""Result 15: describing a node's behavior as a whole, on the LANL logins.

Result 14 scored single routes and found nothing, because each red-team login is ordinary in itself. Here the
unit is a node-day: everything one computer did as a source in one day, or everything one account did.

For each node-day five counts are taken. For a source computer: accounts used, destinations reached, routes
never seen before, accounts never before seen on it, and failed logins. For an account: the mirror image.
Each count is compared two ways, on a log scale, and only "more than normal" counts:
  peers   against all nodes of the same role that day (median and spread)
  own     against the node's own earlier days, once it has three of them
Each comparison becomes a surprise (2 = about 1 in 100), and a node-day's score is the sum.
Trace carries half of yesterday's score forward, so a node that is a little odd on many days builds up.

No labels are used to learn anything. Settings are chosen on days 2 to 10 and frozen; days 11 to 35 are reported.
Days 9 to 35 were already looked at in Result 14 with a different method, so this is not an untouched test.

Run: python3 experiments/lanl_nodes.py /path/to/folder/with/the/five/slices
"""
import collections, gzip, json, math, os, random, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lanl_auth import days

DEV_DAYS = range(2, 11)
TEST_DAYS = range(11, 36)
KS = (10, 50, 100)
CONFIGS = [(mode, decay) for mode in ("peers", "own", "both") for decay in (0.0, 0.5)]
METRICS = 5
MAD_FLOOR = 0.1


def surprisal(z):
    if z <= 0:
        return 0.0
    return min(8.0, -math.log10(max(0.5 * math.erfc(z / math.sqrt(2)), 1e-8)))


def robust(xs):
    xs = sorted(xs)
    med = xs[len(xs) // 2]
    mad = sorted(abs(x - med) for x in xs)[len(xs) // 2]
    return med, max(1.4826 * mad, MAD_FLOOR)


def node_counts(routes, seen):
    """{role: {node: [five log counts]}} for one day."""
    src = collections.defaultdict(lambda: [set(), set(), 0, 0, 0])
    acc = collections.defaultdict(lambda: [set(), set(), 0, 0, 0])
    for (u, s, t), facts in routes.items():
        a, b = src[s], acc[u]
        a[0].add(u); a[1].add(t)
        b[0].add(s); b[1].add(t)
        if (s, t) not in seen["st"]:
            a[2] += 1
        if (u, t) not in seen["ut"]:
            b[2] += 1
        if (u, s) not in seen["us"]:
            a[3] += 1
            b[3] += 1
        if "failed" in facts:
            a[4] += 1
            b[4] += 1
    pack = lambda d: {n: [math.log1p(len(v[0])), math.log1p(len(v[1])), math.log1p(v[2]), math.log1p(v[3]), math.log1p(v[4])] for n, v in d.items()}
    return {"source": pack(src), "account": pack(acc)}


def main(folder, out_path="results/lanl_nodes_v0.16.json"):
    red_nodes = {"source": collections.defaultdict(set), "account": collections.defaultdict(set)}
    red_routes = collections.defaultdict(set)
    for line in gzip.open(os.path.join(folder, "redteam.txt.gz"), "rt"):
        if line.strip():
            t, u, s, d = line.strip().split(",")
            day = (int(t) - 1) // 86400 + 1
            red_nodes["source"][day].add(s)
            red_nodes["account"][day].add(u)
            red_routes[day].add((u, s, d))
    seen = {"st": set(), "ut": set(), "us": set()}
    history = {"source": collections.defaultdict(list), "account": collections.defaultdict(list)}
    trace = {(role, c): collections.defaultdict(float) for role in history for c in CONFIGS}
    rng = random.Random(0)
    ranks = collections.defaultdict(lambda: collections.defaultdict(list))     # (role, method) -> day -> ranks of red nodes
    covered = collections.defaultdict(lambda: collections.defaultdict(dict))    # method -> day -> k -> red routes on flagged sources
    sizes = {"source": {}, "account": {}}
    present = {"source": {}, "account": {}}
    red_route_count = {}
    main_source_rank = collections.defaultdict(dict)
    for day, routes in days(folder):
        counts = node_counts(routes, seen)
        if day >= 2:
            red_today = {k for k in red_routes.get(day, ()) if k in routes}
            red_route_count[day] = len(red_today)
            for role in ("source", "account"):
                nodes = counts[role]
                targets = [n for n in red_nodes[role].get(day, ()) if n in nodes]
                sizes[role][day], present[role][day] = len(nodes), len(targets)
                peer_stats = [robust([v[m] for v in nodes.values()]) for m in range(METRICS)]
                s_peer, s_own = {}, {}
                for n, v in nodes.items():
                    s_peer[n] = sum(surprisal((v[m] - peer_stats[m][0]) / peer_stats[m][1]) for m in range(METRICS))
                    h = history[role][n]
                    if len(h) >= 3:
                        tot = 0.0
                        for m in range(METRICS):
                            med, spread = robust([x[m] for x in h])
                            tot += surprisal((v[m] - med) / spread)
                        s_own[n] = tot
                    else:
                        s_own[n] = s_peer[n]                 # no record of its own yet: judge it against its peers
                for mode, decay in CONFIGS:
                    base = s_peer if mode == "peers" else s_own if mode == "own" else {n: s_peer[n] + s_own[n] for n in nodes}
                    tr = trace[(role, (mode, decay))]
                    score = {n: base[n] + decay * tr.get(n, 0.0) for n in nodes}
                    for n in list(tr):
                        if n not in score:
                            tr[n] *= decay
                    for n, v in score.items():
                        tr[n] = v
                    order = sorted(score, key=lambda n: (-score[n], rng.random()))
                    pos = {n: i + 1 for i, n in enumerate(order)}
                    ranks[(role, (mode, decay))][day] = [pos[n] for n in targets]
                    if role == "source":
                        for k in KS:
                            top = set(order[:k])
                            covered[(mode, decay)][day][k] = sum(1 for (u, s, t) in red_today if s in top)
                        if "C17693" in pos:
                            main_source_rank[str((mode, decay))][day] = pos["C17693"]
                for name, m in (("baseline_new_routes", 2), ("baseline_partners", 0)):
                    order = sorted(nodes, key=lambda n: (-nodes[n][m], rng.random()))
                    pos = {n: i + 1 for i, n in enumerate(order)}
                    ranks[(role, name)][day] = [pos[n] for n in targets]
                    if role == "source":
                        for k in KS:
                            top = set(order[:k])
                            covered[name][day][k] = sum(1 for (u, s, t) in red_today if s in top)
                ranks[(role, "random")][day] = [rng.randrange(len(nodes)) + 1 for _ in targets]
        for role in ("source", "account"):
            for n, v in counts[role].items():
                history[role][n].append(v)
        for (u, s, t) in routes:
            seen["st"].add((s, t)); seen["ut"].add((u, t)); seen["us"].add((u, s))
        print(f"day {day}: {len(counts['source']):,} sources, {len(counts['account']):,} accounts", flush=True)

    def summary(role, method, which):
        rs = [r for d in which for r in ranks[(role, method)].get(d, [])]
        total = sum(present[role].get(d, 0) for d in which)
        out = {"red_node_days": total, "median_rank": st.median(rs) if rs else None}
        for k in KS:
            out[f"in_daily_top_{k}"] = round(sum(r <= k for r in rs) / total, 3) if total else None
        return out

    def route_cover(method, which):
        total = sum(red_route_count.get(d, 0) for d in which)
        return {f"top_{k}": round(sum(covered[method].get(d, {}).get(k, 0) for d in which) / total, 3) for k in KS}

    dev = {str(c): summary("source", c, DEV_DAYS) for c in CONFIGS}
    chosen = max(CONFIGS, key=lambda c: (dev[str(c)]["in_daily_top_10"], dev[str(c)]["in_daily_top_50"], -dev[str(c)]["median_rank"]))
    dev_acc = {str(c): summary("account", c, DEV_DAYS) for c in CONFIGS}
    chosen_acc = max(CONFIGS, key=lambda c: (dev_acc[str(c)]["in_daily_top_100"], -dev_acc[str(c)]["median_rank"]))
    methods = [chosen, "baseline_new_routes", "baseline_partners", "random"]
    res = {"sources_per_day_mean": round(st.mean(sizes["source"].values())), "accounts_per_day_mean": round(st.mean(sizes["account"].values())),
           "dev_days": [2, 10], "test_days": [11, 35], "dev_sources": dev, "chosen_for_sources": list(chosen), "dev_accounts": dev_acc, "chosen_for_accounts": list(chosen_acc),
           "test_sources": {str(m): summary("source", m, TEST_DAYS) for m in methods},
           "test_sources_all_configs_for_the_record": {str(c): summary("source", c, TEST_DAYS) for c in CONFIGS},
           "test_red_routes_on_flagged_sources": {str(m): route_cover(m, TEST_DAYS) for m in methods[:3]},
           "test_accounts": {str(m): summary("account", m, TEST_DAYS) for m in [chosen_acc, "baseline_new_routes", "baseline_partners", "random"]},
           "main_red_source_rank_by_day": main_source_rank.get(str(chosen), {})}
    print("\nsources per day", res["sources_per_day_mean"], "accounts per day", res["accounts_per_day_mean"])
    print("chosen on days 2 to 10: sources", chosen, dev[str(chosen)], "| accounts", chosen_acc, dev_acc[str(chosen_acc)])
    for m in methods:
        print(f"  test sources  {str(m):22s}", res["test_sources"][str(m)], "red routes on flagged sources:", res["test_red_routes_on_flagged_sources"].get(str(m), ""))
    for m, v in res["test_accounts"].items():
        print(f"  test accounts {m:22s}", v)
    print("  main red-team source, rank by day:", res["main_red_source_rank_by_day"])
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    json.dump(res, open(out_path, "w"), indent=1)
    return res


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/data/lanl")
