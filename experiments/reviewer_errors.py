"""Result 19: how good must the reviewer be, and does a plain watch list do as well?

Two questions left open by Result 18, with MNE-Physarum frozen as in v0.18.

1. The rival that was not run: the count of never-seen routes plus a watch list. The same reviewer reads that
   list's top ten each day. A computer the reviewer holds goes on the watch list and is ranked first on every
   later day it is active, until a later review clears it.
2. An imperfect reviewer, the stand-in for a language model in that seat. Two error rates:
   false clear    = chance that a computer with red-team activity today is waved through as innocent;
   false escalate = chance that an innocent computer is held instead of cleared.
   Each method is reviewed on its own top ten with the same error rates.

Added in v0.21 (Result 20): the second design, MnePhysarum2, and a watch list that weighs verdicts the way
it does. From v0.21 the reviewer judges a computer's whole open case: a held computer with red-team history
is still a red case on a day when it does nothing wrong.

Run: python3 experiments/reviewer_errors.py sim     (harsh made-up network, 20 worlds, a few minutes)
     python3 experiments/reviewer_errors.py lanl /path/to/slices   (real logins, three reviewer seeds)
"""
import collections, gzip, json, os, random, statistics as st, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from curryswarm.mnephys import MnePhysarum, MnePhysarum2

BIG = 1e9
NAMES = ("mne_physarum", "new_routes_watch_list", "new_routes_voting_watch_list", "mne_physarum_2")
MEMORY = 14


class Reviewer:
    def __init__(self, false_clear, false_escalate, seed):
        self.fc, self.fe, self.rng = false_clear, false_escalate, random.Random(seed)

    def held(self, top, red_today, red_case=()):
        """The computers in `top` that the reviewer does not clear.

        The reviewer judges a computer's whole open case, not only today: a computer already held for a day
        that truly had red-team activity (red_case) is still a red case on a day when it does nothing wrong.
        """
        out = set()
        for s in top:
            if s in red_today or s in red_case:
                if self.rng.random() >= self.fc:
                    out.add(s)
            elif self.rng.random() < self.fe:
                out.add(s)
        return out


class Arm:
    """One error setting: an MNE-Physarum network and a watch-list rival, each with its own reviewer."""
    def __init__(self, fc, fe, seed, burn_in):
        self.fc, self.fe, self.seed = fc, fe, seed
        self.model = MnePhysarum(gated=True, burn_in=burn_in)
        self.model2 = MnePhysarum2(gated=True, burn_in=burn_in)
        self.rev_m, self.rev_w, self.rev_2 = Reviewer(fc, fe, seed * 2 + 1), Reviewer(fc, fe, seed * 2 + 2), Reviewer(fc, fe, seed * 2 + 3)
        self.watch, self.tie = set(), random.Random(seed + 7)
        self.case_w, self.case_2, self.case_v = set(), set(), set()   # held computers whose case includes a truly red day
        self.rev_v, self.watch_v, self.votes = Reviewer(fc, fe, seed * 2 + 4), set(), collections.defaultdict(list)

    def day(self, routes, day, newr, red_today):
        sc = self.model.score(routes, day)
        order_m = sorted(sc, key=lambda s: (-sc[s], self.tie.random()))
        order_w = sorted(newr, key=lambda s: (-(newr[s] + (BIG if s in self.watch else 0)), self.tie.random()))
        top = order_m[:10]
        self.model.learn(cleared=set(top) - self.rev_m.held(top, red_today))
        top = order_w[:10]
        held = self.rev_w.held(top, red_today, self.case_w)
        self.watch = (self.watch - set(top)) | held
        self.case_w = (self.case_w - set(top)) | (held & (set(red_today) | self.case_w))
        order_v = sorted(newr, key=lambda s: (-(newr[s] + (BIG if s in self.watch_v else 0)), self.tie.random()))
        top = order_v[:10]
        held = self.rev_v.held(top, red_today, self.case_v)
        for s in top:                                         # the same weighing of verdicts as the second design
            v = [x for x in self.votes[s] if day - x[0] <= MEMORY] + [(day, 1 if s in held else -1)]
            self.votes[s] = v
            if sum(x[1] for x in v) > 0:
                self.watch_v.add(s)
                if s in red_today:
                    self.case_v.add(s)
            else:
                self.watch_v.discard(s)
                self.case_v.discard(s)
        sc = self.model2.score(routes, day)
        order_2 = sorted(sc, key=lambda s: (-sc[s], self.tie.random()))
        top = order_2[:10]
        held = self.rev_2.held(top, red_today, self.case_2)
        self.model2.learn(cleared=set(top) - held, held=held)
        self.case_2 = {s for s in self.case_2 | (held & set(red_today)) if s in self.model2.held}
        return order_m, order_w, order_v, order_2


def new_route_counts(routes, seen):
    newr = collections.Counter()
    for (u, s, t) in routes:
        newr[s] += (s, t) not in seen
    return newr


def sim_world(args):
    seed, grid, noisy, harsh = args
    import mne_physarum_sim as S
    world, red_src, red_routes = S.make_world(seed, noisy, harsh)
    arms = [Arm(fc, fe, seed, 5) for fc, fe in grid]
    seen, rows = set(), []
    for day in range(1, S.DAYS + 1):
        routes = world[day]
        newr = new_route_counts(routes, seen)
        red_today = red_src.get(day, set())
        for a in arms:
            om, ow, ov, o2 = a.day(routes, day, newr, red_today)
            for name, order in (("mne_physarum", om), ("new_routes_watch_list", ow), ("new_routes_voting_watch_list", ov), ("mne_physarum_2", o2)):
                pos = {s: i + 1 for i, s in enumerate(order)}
                for s in red_today:
                    n = sum(1 for r in red_routes[day] if r[1] == s)
                    rows.append((a.fc, a.fe, name, seed, day, pos[s], "burst" if day in S.BURST and n > 20 else "quiet"))
        for (u, s, t) in routes:
            seen.add((s, t))
    return rows


def run_sim(out_path="results/reviewer_errors_sim_v0.20.json", seeds=range(100, 120), rates=(0.0, 0.1, 0.3, 0.5), noisy=False, harsh=True):
    grid = [(fc, fe) for fc in rates for fe in rates]
    with Pool(2) as p:
        rows = [r for part in p.map(sim_world, [(s, grid, noisy, harsh) for s in seeds]) for r in part]
    res = {}
    for name in NAMES:
        print(f"\n{name}: intruder's quiet days in the daily top 10 ({len(list(seeds))} worlds); rows false clear, columns false escalate")
        print("          " + "".join(f"{fe:>8.0%}" for fe in rates))
        for fc in rates:
            line = []
            for fe in rates:
                per = collections.defaultdict(list)
                for r in rows:
                    if r[0] == fc and r[1] == fe and r[2] == name and r[6] == "quiet":
                        per[r[3]].append(r[5] <= 10)
                shares = [sum(v) / len(v) for v in per.values()]
                m, se = st.mean(shares), st.stdev(shares) / len(shares) ** 0.5
                res[f"{name}|false_clear={fc}|false_escalate={fe}"] = {"quiet_in_top_10": round(m, 3), "se": round(se, 3)}
                line.append(f"{m:8.1%}")
            print(f"  {fc:>6.0%}  " + "".join(line))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    json.dump(res, open(out_path, "w"), indent=1)
    return res


def lanl_seed(args):
    folder, seed, grid = args
    from lanl_auth import days
    red_src, red_routes = collections.defaultdict(set), collections.defaultdict(set)
    for line in gzip.open(os.path.join(folder, "redteam.txt.gz"), "rt"):
        if line.strip():
            t, u, s, d = line.strip().split(",")
            day = (int(t) - 1) // 86400 + 1
            red_src[day].add(s)
            red_routes[day].add((u, s, d))
    arms = [Arm(fc, fe, seed, 1) for fc, fe in grid]
    seen, rows = set(), []
    for day, routes in days(folder):
        newr = new_route_counts(routes, seen)
        red_today = red_src.get(day, set())
        n_by_src = collections.Counter(r[1] for r in red_routes.get(day, ()) if r in routes)
        for a in arms:
            om, ow, ov, o2 = a.day(routes, day, newr, red_today)
            if day >= 2:
                for name, order in (("mne_physarum", om), ("new_routes_watch_list", ow), ("new_routes_voting_watch_list", ov), ("mne_physarum_2", o2)):
                    pos = {s: i + 1 for i, s in enumerate(order)}
                    for s in red_today:
                        if s in pos:
                            rows.append((a.fc, a.fe, name, seed, day, pos[s], n_by_src[s], s == "C17693"))
        for (u, s, t) in routes:
            seen.add((s, t))
    return rows


def run_lanl(folder, out_path="results/reviewer_errors_lanl_v0.20.json", seeds=(0, 1, 2), rates=(0.0, 0.25, 0.5)):
    grid = [(fc, fe) for fc in rates for fe in rates]
    with Pool(2) as p:
        rows = [r for part in p.map(lanl_seed, [(folder, s, grid) for s in seeds]) for r in part]
    res = {}
    for name in NAMES:
        print(f"\n{name}: red-team routes on the daily top 10, days 11 to 35 (mean of {len(seeds)} reviewer seeds, range in brackets); rows false clear, columns false escalate")
        for fc in rates:
            line = []
            for fe in rates:
                vals, mains = [], []
                for seed in seeds:
                    rs = [r for r in rows if r[0] == fc and r[1] == fe and r[2] == name and r[3] == seed]
                    late = [r for r in rs if r[4] >= 11]
                    vals.append(sum(r[6] for r in late if r[5] <= 10) / sum(r[6] for r in late))
                    mains.append({r[4]: r[5] for r in rs if r[7]})
                res[f"{name}|false_clear={fc}|false_escalate={fe}"] = {"red_routes_on_top_10_days_11_to_35": [round(v, 3) for v in vals],
                                                                        "main_red_computer_rank_by_day": mains}
                line.append(f"  fe {fe:.0%}: {st.mean(vals):6.1%} [{min(vals):.1%} to {max(vals):.1%}]")
            print(f"  fc {fc:>4.0%}" + "".join(line))
    for name in NAMES:
        print(f"  {name}, perfect reviewer, main red computer rank by day:", res[f"{name}|false_clear=0.0|false_escalate=0.0"]["main_red_computer_rank_by_day"][0])
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    json.dump(res, open(out_path, "w"), indent=1)
    return res


if __name__ == "__main__":
    if sys.argv[1:2] == ["lanl"]:
        run_lanl(sys.argv[2] if len(sys.argv) > 2 else "/home/claude/data/lanl")
    else:
        run_sim()
