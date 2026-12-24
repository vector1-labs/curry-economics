"""Result 16: a blended method on the LANL logins. Slime-mold tubes, sprouting rates and contact tracing.

Three ideas from different fields, joined:

tubes     (slime mold) Every route that gets used is a tube: account to source, source to destination.
          Use keeps a tube alive and disuse lets it die after `memory` days. The network of live tubes is
          the swarm's picture of normal, and it forgets.
sprouting (statistics) Each computer has its own habit of growing new tubes. A help desk grows many every
          day, a desktop almost none. The habit is a rate learned from the computer's own past, pulled
          toward the average computer when it has little past. Today's count of new tubes is scored by how
          unlikely it is given that rate. This replaces "is this count large?" with "is it large for this node?".
quarantine (immunology, added in a second round) A day that is surprising for a node is not allowed to teach
          that node's habit, and the tubes it grew that day do not come alive. Without this an intruder who
          keeps going becomes normal: the first round ranked the attacker's computer 2nd on day 9 and 975th
          five days later, because its own bursts had raised its learned habit.
taint     (epidemiology) When a computer sprouts surprisingly, the accounts and destinations on its new tubes
          are marked. The mark fades by `fade` a day. A computer that tomorrow grows a new tube to a marked
          account or destination inherits part of the mark, and a marked computer keeps part of its own.
          This is contact tracing, and it is meant for the quiet days when counts alone say nothing.

No labels are used to learn anything. Settings are chosen on days 2 to 10 and frozen; days 11 to 35 are reported.
Days 9 to 35 were already looked at in Results 14 and 15, and the design below was made knowing what the red
team did (one computer, many accounts). This is therefore a method built on seen data, not a clean test.

Related published work: models of new-edge formation for this same dataset, for example Metelli and Heard,
"On Bayesian new edge prediction and anomaly detection in computer networks", Annals of Applied Statistics 2019.
The sprouting part is a simple cousin of those models. Tubes that die and taint are this project's additions.

Run: python3 experiments/lanl_physarum.py /path/to/folder/with/the/five/slices
"""
import collections, gzip, json, math, os, random, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lanl_auth import days

DEV_DAYS = range(2, 11)
TEST_DAYS = range(11, 36)
KS = (10, 50, 100)
CONFIGS = [(memory, taint, quarantine) for memory in (None, 14) for taint in (False, True) for quarantine in (False, True)]
QUARANTINE_AT = 2.0      # a day this surprising for the node (about 1 in 100) is not allowed to become part of its normal
PRIOR_DAYS = 5.0
FADE = 0.7
CAP = 12.0


def tail_surprise(k, lam):
    """-log10 of the chance of k or more new tubes when the node's habit is lam a day."""
    if k <= 0:
        return 0.0
    lam = max(lam, 1e-6)
    if k > lam:                                   # far tail: first term times a geometric bound
        log_term = -lam + k * math.log(lam) - math.lgamma(k + 1)
        log_tail = log_term - math.log(1.0 - lam / (k + 1.0))
        return min(CAP, max(0.0, -log_tail / math.log(10)))
    cdf, term = 0.0, math.exp(-lam)
    for i in range(k):
        cdf += term
        term *= lam / (i + 1)
    return min(CAP, max(0.0, -math.log10(max(1.0 - cdf, 1e-12))))


class Blend:
    def __init__(self, memory, taint, quarantine=False):
        self.memory, self.use_taint, self.quarantine = memory, taint, quarantine
        self.last = {"us": {}, "st": {}}                       # tube -> day last used
        self.sprouts = {"a": collections.Counter(), "r": collections.Counter()}   # source -> new tubes grown so far
        self.active = collections.Counter()                    # source -> days active
        self.taint = {"u": collections.defaultdict(float), "s": collections.defaultdict(float), "t": collections.defaultdict(float)}

    def alive(self, kind, key, day):
        d = self.last[kind].get(key)
        return d is not None and (self.memory is None or day - d <= self.memory)

    def score(self, routes, day):
        new_a, new_r = collections.defaultdict(set), collections.defaultdict(set)
        sources = set()
        for (u, s, t) in routes:
            sources.add(s)
            if not self.alive("us", (u, s), day):
                new_a[s].add(u)
            if not self.alive("st", (s, t), day):
                new_r[s].add(t)
        tot_days = sum(self.active.values()) or 1
        base = {"a": sum(self.sprouts["a"].values()) / tot_days, "r": sum(self.sprouts["r"].values()) / tot_days}
        scores, own = {}, {}
        for s in sources:
            n = self.active[s]
            lam_a = (self.sprouts["a"][s] + PRIOR_DAYS * base["a"]) / (n + PRIOR_DAYS)
            lam_r = (self.sprouts["r"][s] + PRIOR_DAYS * base["r"]) / (n + PRIOR_DAYS)
            sprout = tail_surprise(len(new_a[s]), lam_a) + tail_surprise(len(new_r[s]), lam_r)
            own[s] = sprout
            if self.use_taint:
                carried = sum(self.taint["u"].get(u, 0.0) for u in new_a[s]) + sum(self.taint["t"].get(t, 0.0) for t in new_r[s])
                scores[s] = sprout + math.log10(1.0 + carried) + 0.5 * self.taint["s"].get(s, 0.0)
            else:
                scores[s] = sprout
        self._today = (new_a, new_r, own, sources)
        return scores

    def learn(self, routes, day):
        new_a, new_r, own, sources = self._today
        if self.use_taint:
            for kind in self.taint:
                for k in list(self.taint[kind]):
                    self.taint[kind][k] *= FADE
                    if self.taint[kind][k] < 0.05:
                        del self.taint[kind][k]
            for s in sources:
                if own[s] >= 2.0:                                # about 1 in 100 for this computer
                    self.taint["s"][s] = max(self.taint["s"][s], own[s])
                    for u in new_a[s]:
                        self.taint["u"][u] = max(self.taint["u"][u], own[s] / max(1, len(new_a[s])) ** 0.5)
                    for t in new_r[s]:
                        self.taint["t"][t] = max(self.taint["t"][t], own[s] / max(1, len(new_r[s])) ** 0.5)
        held = {s for s in sources if own[s] >= QUARANTINE_AT} if self.quarantine else set()
        for s in sources:
            if s in held:
                continue                                       # a surprising day does not teach the node's habit
            self.active[s] += 1
            self.sprouts["a"][s] += len(new_a[s])
            self.sprouts["r"][s] += len(new_r[s])
        for (u, s, t) in routes:
            if s in held:                                      # and its new tubes do not come alive; old ones stay alive
                if self.alive("us", (u, s), day):
                    self.last["us"][(u, s)] = day
                if self.alive("st", (s, t), day):
                    self.last["st"][(s, t)] = day
                continue
            self.last["us"][(u, s)] = day
            self.last["st"][(s, t)] = day


def main(folder, out_path="results/lanl_physarum_v0.17.json"):
    red_src, red_routes = collections.defaultdict(set), collections.defaultdict(set)
    for line in gzip.open(os.path.join(folder, "redteam.txt.gz"), "rt"):
        if line.strip():
            t, u, s, d = line.strip().split(",")
            day = (int(t) - 1) // 86400 + 1
            red_src[day].add(s)
            red_routes[day].add((u, s, d))
    models = {c: Blend(*c) for c in CONFIGS}
    seen_st, rng = set(), random.Random(0)
    ranks = collections.defaultdict(lambda: collections.defaultdict(list))
    covered = collections.defaultdict(lambda: collections.defaultdict(dict))
    present, red_count, main_rank = {}, {}, collections.defaultdict(dict)
    for day, routes in days(folder):
        red_today = {k for k in red_routes.get(day, ()) if k in routes}
        sources = {s for (_, s, _) in routes}
        targets = [s for s in red_src.get(day, ()) if s in sources]
        present[day], red_count[day] = len(targets), len(red_today)
        scored = {}
        for c, m in models.items():
            scored[c] = m.score(routes, day)
        accounts, newr = collections.defaultdict(set), collections.Counter()
        for (u, s, t) in routes:
            accounts[s].add(u)
            if (s, t) not in seen_st:
                newr[s] += 1
        scored["baseline_most_accounts"] = {s: float(len(accounts[s])) for s in sources}
        scored["baseline_most_new_routes"] = {s: float(newr[s]) for s in sources}
        scored["random"] = {s: rng.random() for s in sources}
        if day >= 2:
            for name, sc in scored.items():
                order = sorted(sc, key=lambda s: (-sc[s], rng.random()))
                pos = {s: i + 1 for i, s in enumerate(order)}
                ranks[name][day] = [pos[s] for s in targets]
                for k in KS:
                    top = set(order[:k])
                    covered[name][day][k] = sum(1 for (u, s, t) in red_today if s in top)
                if "C17693" in pos and "C17693" in targets:
                    main_rank[str(name)][day] = pos["C17693"]
        for c, m in models.items():
            m.learn(routes, day)
        for (u, s, t) in routes:
            seen_st.add((s, t))
        print(f"day {day}: {len(sources):,} sources, {len(targets)} red-team sources", flush=True)

    def summary(name, which):
        rs = [r for d in which for r in ranks[name].get(d, [])]
        total = sum(present.get(d, 0) for d in which)
        routes_total = sum(red_count.get(d, 0) for d in which)
        out = {"red_source_days": total, "median_rank": st.median(rs) if rs else None}
        for k in KS:
            out[f"in_daily_top_{k}"] = round(sum(r <= k for r in rs) / total, 3)
            out[f"red_routes_on_top_{k}"] = round(sum(covered[name].get(d, {}).get(k, 0) for d in which) / routes_total, 3)
        return out

    dev = {str(c): summary(c, DEV_DAYS) for c in CONFIGS}
    chosen = max(CONFIGS, key=lambda c: (dev[str(c)]["in_daily_top_10"], dev[str(c)]["in_daily_top_50"], -dev[str(c)]["median_rank"]))
    names = [chosen, "baseline_most_accounts", "baseline_most_new_routes", "random"]
    res = {"dev_days": [2, 10], "test_days": [11, 35], "dev": dev, "dev_baselines": {n: summary(n, DEV_DAYS) for n in names[1:]},
           "chosen_on_dev": list(chosen), "test": {str(n): summary(n, TEST_DAYS) for n in names},
           "test_all_configs_for_the_record": {str(c): summary(c, TEST_DAYS) for c in CONFIGS},
           "all_days_2_to_35": {str(n): summary(n, range(2, 36)) for n in names},
           "main_red_source_rank_by_day": {str(n): main_rank.get(str(n), {}) for n in names[:3]}}
    print("\nchosen on days 2 to 10 (memory in days, taint, quarantine):", chosen)
    for n in names:
        print(f"  dev  {str(n):26s}", (dev.get(str(n)) or res["dev_baselines"].get(n)))
    for n in names:
        print(f"  test {str(n):26s}", res["test"][str(n)])
    for n in names[:3]:
        print(f"  main red-team computer, rank by day, {str(n)}:", res["main_red_source_rank_by_day"][str(n)])
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    json.dump(res, open(out_path, "w"), indent=1)
    return res


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/data/lanl")
