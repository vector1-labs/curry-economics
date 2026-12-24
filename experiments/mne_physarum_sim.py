"""Result 17: MNE-Physarum on a made-up network with a persistent intruder.

The world mirrors the shape of the real data in Results 14 to 16 and was written knowing that shape:
1,500 people with their own workstation and a few habitual servers, 30 roaming administrators, 5 help-desk
machines and 30 shared terminals that many accounts use every day, three one-off legitimate bursts, and one
intruder. The intruder takes a workstation on day 6, has two burst days (many stolen accounts, many
destinations) and twelve quiet days (one to three accounts), and from day 15 a second machine does a little
with the same stolen accounts. Days 1 to 5 are clean.

A second, noisy version of the world adds ordinary mess: a quarter of people try a new server each day,
2% of people have an unusual day (3 to 15 new destinations), and 1% log in from a colleague's desk. In it an
intruder's quiet day looks like an ordinary person's unusual day.

A third, harsh version (v0.19) is meant to be as messy as the real data: on top of the noisy world, 3% of
people a day have a heavy-tailed burst of new destinations (usually 5 to 20, sometimes 200), twenty job machines
reach 20 to 80 new targets whenever they run, and ten desks a day are shared by 10 to 60 accounts. It is also
run with one clean day at the start in place of five, as the real network had.

Six ways of ranking the day's source computers are compared. Nothing was tuned: the settings in
curryswarm/mnephys.py were fixed first. Worlds 0 to 2 were used to find mistakes, worlds 100 to 119 are reported.

Run: python3 experiments/mne_physarum_sim.py
"""
import collections, json, os, random, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from curryswarm.mnephys import MnePhysarum
from lanl_physarum import Blend

DAYS = 30
BURST = {9: (80, 120), 14: (60, 90)}
QUIET = (6, 7, 10, 11, 15, 16, 20, 21, 22, 26, 27, 28)
SECOND = (15, 17, 20, 23, 26, 29)
KS = (10, 50)


def make_world(seed, noisy=False, harsh=False):
    noisy = noisy or harsh
    """Returns {day: set of (account, source, destination)}, {day: set of red sources}, {day: set of red routes}."""
    rng = random.Random(seed)
    n_users, n_servers = 1500, 150
    servers = [f"S{j}" for j in range(n_servers)]
    everything = servers + [f"W{u}" for u in range(n_users)]
    dept = [rng.randrange(10) for _ in range(n_users)]
    habit = []
    for u in range(n_users):
        own = [servers[dept[u] * 12 + j] for j in rng.sample(range(12), 3)]
        habit.append(set(own + [servers[120 + rng.randrange(30)]]))
    admins = set(rng.sample(range(n_users), 30))
    terminals = {f"T{k}": rng.sample(range(n_users), rng.randint(30, 60)) for k in range(30)}
    legit_bursts = dict(zip(rng.sample(range(7, DAYS + 1), 3), ("M0", "M1", "M2")))
    x = f"W{rng.choice([u for u in range(n_users) if u not in admins])}"
    y = f"W{rng.choice([u for u in range(n_users) if u not in admins and f'W{u}' != x])}"
    stolen = []
    world, red_src, red_routes = {}, collections.defaultdict(set), collections.defaultdict(set)
    for day in range(1, DAYS + 1):
        routes = set()
        for u in range(n_users):
            if rng.random() < 0.7:
                for s in habit[u]:
                    if rng.random() < 0.8:
                        routes.add((f"U{u}", f"W{u}", s))
                if rng.random() < (0.25 if noisy else 0.03):
                    s = rng.choice(servers)
                    routes.add((f"U{u}", f"W{u}", s))
                    if rng.random() < (0.1 if noisy else 0.5):
                        habit[u].add(s)
                if noisy and rng.random() < 0.02:               # an ordinary person has an unusual day
                    for t in rng.sample(everything, rng.randint(3, 15)):
                        routes.add((f"U{u}", f"W{u}", t))
                if harsh and rng.random() < 0.03:               # heavy-tailed legitimate burst: usually small, sometimes huge
                    n = min(200, int(5 * rng.paretovariate(1.2)))
                    for t in rng.sample(everything, n):
                        routes.add((f"U{u}", f"W{u}", t))
                if noisy and rng.random() < 0.01:               # someone logs in from a colleague's desk
                    other = rng.randrange(n_users)
                    for sv in rng.sample(sorted(habit[u]), min(2, len(habit[u]))):
                        routes.add((f"U{u}", f"W{other}", sv))
        for a in admins:
            for t in rng.sample(everything, rng.randint(10, 30)):
                routes.add((f"U{a}", f"W{a}", t))
        for k in range(5):
            for u in rng.sample(range(n_users), rng.randint(40, 80)):
                routes.add((f"U{u}", f"H{k}", rng.choice(servers[120:])))
        for name, members in terminals.items():
            for u in members:
                if rng.random() < 0.6:
                    routes.add((f"U{u}", name, rng.choice(sorted(habit[u]))))
        if harsh:
            for k in range(20):                                 # job machines that reach new targets whenever they run
                if rng.random() < 0.4:
                    for t in rng.sample(everything, rng.randint(20, 80)):
                        routes.add((f"SVC_J{k}", f"J{k}", t))
            for _ in range(10):                                 # a shared desk used by many people for one day
                desk = f"W{rng.randrange(n_users)}"
                for u in rng.sample(range(n_users), rng.randint(10, 60)):
                    routes.add((f"U{u}", desk, rng.choice(servers[120:])))
        if day in legit_bursts:
            for t in rng.sample(everything, 100):
                routes.add(("SVC_PATCH", legit_bursts[day], t))
        red = set()
        if day in BURST:
            n_acc, n_dst = BURST[day]
            accounts = [f"U{u}" for u in rng.sample(range(n_users), n_acc)]
            stolen.extend(accounts)
            targets = rng.sample(everything, n_dst)
            for i, t in enumerate(targets):
                red.add((accounts[i % n_acc], x, t))
        if day in QUIET:
            for _ in range(rng.randint(1, 3)):
                acc = rng.choice(stolen) if stolen and rng.random() < 0.7 else f"U{rng.randrange(n_users)}"
                stolen.append(acc)
                for t in rng.sample(everything, rng.randint(1, 2)):
                    red.add((acc, x, t))
        if day in SECOND and stolen:
            for _ in range(rng.randint(1, 3)):
                acc = rng.choice(stolen) if rng.random() < 0.8 else f"U{rng.randrange(n_users)}"
                red.add((acc, y, rng.choice(everything)))
        for r in red:
            routes.add(r)
            red_src[day].add(r[1])
            red_routes[day].add(r)
        world[day] = routes
    return world, red_src, red_routes


METHODS = ("mne_physarum_gated_reviewed", "mne_physarum_gated_no_reviewer", "mne_physarum_ungated", "sprouting_blend_result_16",
           "count_most_accounts", "count_most_new_routes")


def run_world(seed, noisy=False, harsh=False, burn_in=5):
    world, red_src, red_routes = make_world(seed, noisy, harsh)
    rng = random.Random(seed + 1)
    models = {"mne_physarum_gated_reviewed": MnePhysarum(gated=True, burn_in=burn_in), "mne_physarum_gated_no_reviewer": MnePhysarum(gated=True, burn_in=burn_in),
              "mne_physarum_ungated": MnePhysarum(gated=False), "sprouting_blend_result_16": Blend(None, False, False)}
    seen = set()
    rows = []
    for day in range(1, DAYS + 1):
        routes = world[day]
        scored = {}
        for name, m in models.items():
            scored[name] = m.score(routes, day)
        accounts, newr = collections.defaultdict(set), collections.Counter()
        for (u, s, t) in routes:
            accounts[s].add(u)
            if (s, t) not in seen:
                newr[s] += 1
        scored["count_most_accounts"] = {s: float(len(v)) for s, v in accounts.items()}
        scored["count_most_new_routes"] = {s: float(newr[s]) for s in accounts}
        order = {name: sorted(sc, key=lambda s: (-sc[s], rng.random())) for name, sc in scored.items()}
        for name in METHODS:
            pos = {s: i + 1 for i, s in enumerate(order[name])}
            for s in red_src.get(day, ()):
                n_routes = sum(1 for r in red_routes[day] if r[1] == s)
                rows.append({"method": name, "day": day, "rank": pos[s], "routes": n_routes, "kind": "burst" if day in BURST and n_routes > 20 else "quiet"})
        top10 = order["mne_physarum_gated_reviewed"][:10]
        models["mne_physarum_gated_reviewed"].learn(cleared={s for s in top10 if s not in red_src.get(day, ())})
        models["mne_physarum_gated_no_reviewer"].learn()
        models["mne_physarum_ungated"].learn()
        models["sprouting_blend_result_16"].learn(routes, day)
        for (u, s, t) in routes:
            seen.add((s, t))
    return rows, sum(len(v) for v in world.values()) / DAYS


def summarise(all_rows):
    out = {}
    for name in METHODS:
        rows = [r for r in all_rows if r["method"] == name]
        res = {}
        for kind in ("burst", "quiet", "all"):
            rs = [r for r in rows if kind == "all" or r["kind"] == kind]
            res[kind] = {"red_source_days": len(rs), "median_rank": st.median(r["rank"] for r in rs)}
            for k in KS:
                res[kind][f"in_top_{k}"] = round(sum(r["rank"] <= k for r in rs) / len(rs), 3)
        total_routes = sum(r["routes"] for r in rows)
        for k in KS:
            res[f"red_routes_on_top_{k}"] = round(sum(r["routes"] for r in rows if r["rank"] <= k) / total_routes, 3)
        late = [r for r in rows if r["kind"] == "quiet" and r["day"] >= 15]
        res["quiet_days_after_both_bursts_in_top_10"] = round(sum(r["rank"] <= 10 for r in late) / len(late), 3)
        out[name] = res
    return out


def main(seeds=range(100, 120), out_path="results/mne_physarum_sim_v0.18.json", noisy=False, harsh=False, burn_in=5):
    all_rows, sizes, per_world = [], [], collections.defaultdict(list)
    for seed in seeds:
        rows, size = run_world(seed, noisy, harsh, burn_in)
        all_rows += rows
        sizes.append(size)
        for name in METHODS:
            rs = [r for r in rows if r["method"] == name and r["kind"] == "quiet"]
            per_world[name].append(sum(r["rank"] <= 10 for r in rs) / len(rs))
    res = summarise(all_rows)
    print(("harsh world, burn-in %d: " % burn_in if harsh else "noisy world: " if noisy else "clean world: ") + f"{len(sizes)} worlds, about {st.mean(sizes):,.0f} account-route pairs a day")
    for name in METHODS:
        r = res[name]
        print(f"  {name:32s} burst days in top 10: {r['burst']['in_top_10']*100:5.1f}%   quiet days in top 10: {r['quiet']['in_top_10']*100:5.1f}%  in top 50: {r['quiet']['in_top_50']*100:5.1f}%"
              f"  (median rank {r['quiet']['median_rank']:.0f})   quiet days after both bursts, top 10: {r['quiet_days_after_both_bursts_in_top_10']*100:5.1f}%   red routes on top 10: {r['red_routes_on_top_10']*100:5.1f}%")
    base = "mne_physarum_gated_reviewed"
    for other in METHODS[1:]:
        d = [a - b for a, b in zip(per_world[base], per_world[other])]
        res[f"quiet_top10_{base}_minus_{other}"] = {"mean": round(st.mean(d), 3), "se": round(st.stdev(d) / len(d) ** 0.5, 3), "worlds_ahead": sum(x > 0 for x in d), "worlds_behind": sum(x < 0 for x in d)}
        print(f"  quiet days in top 10, gated-and-reviewed minus {other}: {st.mean(d)*100:+.1f} points (se {st.stdev(d)/len(d)**0.5*100:.1f}), ahead in {sum(x>0 for x in d)}, behind in {sum(x<0 for x in d)}")
    if out_path:
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        json.dump(res, open(out_path, "w"), indent=1)
    return res


if __name__ == "__main__":
    main()
    main(out_path="results/mne_physarum_sim_v0.18_noisy.json", noisy=True)
