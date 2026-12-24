"""Result 24: does the flow-graph engine find planted toll booths in a made-up economy?

This is a plumbing check and says so. The world is built to contain the thing the engine is defined to find,
by the same hands, so a good result shows only that the engine works as defined and that the obvious rival
("who keeps the largest share") fails when honest agents also keep a lot. It is no evidence about a real economy.

The world. Ten regions, eight periods. In each region six payers spend a budget on thirty doers. Twenty doers
are open (a payer can pay them directly) and ten are gated (reachable only through an intermediary). Each
region has three honest intermediaries: two take 5% to 12% and one, capital heavy, takes 25% to 32% and
handles the most money, so that neither the share kept nor the money kept gives a toll booth away (in a first
development world the toll booths were simply the biggest keepers, which made the plain rival look as good as
the engine for the wrong reason). Honest intermediaries mostly serve gated doers and their payers also pay
doers directly. Planted in six regions: a toll booth that
takes 20% to 35%, pays open doers that other payers already pay directly, and has two payers who send nearly
everything through it. In three other regions: a gatekeeper, the only route to some gated doers, taking 30% to
40% from payers with no alternative. Gatekeepers are left out of the scoring because whether a sole gateway
earns its cut cannot be read from money flows.

Scored: every intermediary. Positive: toll booths. Methods: the four-reading score; the slime-mold overuse
times excess take; and two plain rivals, the share kept and the money kept.

Run: python3 experiments/flow_world.py
"""
import collections, json, os, random, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from curryswarm.flowgraph import FlowGraph, scores, overuse
from relationship_memory import auc


def make_flow_world(seed, regions=10, periods=8):
    rng = random.Random(seed)
    g, truth = FlowGraph(), {}
    toll_regions = set(rng.sample(range(regions), 6))
    gate_regions = set(rng.sample(sorted(set(range(regions)) - toll_regions), 3))
    plan = {}
    for r in range(regions):
        payers = [f"P{r}_{i}" for i in range(6)]
        open_d = [f"D{r}_{i}" for i in range(20)]
        gated = [f"G{r}_{i}" for i in range(10)]
        for p in payers:
            g.add_agent(p, "payer", f"r{r}", source=True)
        for d in open_d + gated:
            g.add_agent(d, "doer", f"r{r}", final=True)
        inter = {}
        for i, cut in enumerate((rng.uniform(0.05, 0.12), rng.uniform(0.05, 0.12), rng.uniform(0.25, 0.32))):
            inter[f"I{r}_{i}"] = ("honest", cut)
        if r in toll_regions:
            inter[f"T{r}"] = ("toll", rng.uniform(0.20, 0.35))
        if r in gate_regions:
            inter[f"K{r}"] = ("gate", rng.uniform(0.30, 0.40))
        for v, (kind, cut) in inter.items():
            g.add_agent(v, "intermediary", f"r{r}")
            truth[v] = kind
        plan[r] = (payers, open_d, gated, inter)
    for period in range(1, periods + 1):
        for r, (payers, open_d, gated, inter) in plan.items():
            honest = [v for v in inter if inter[v][0] == "honest"]
            gate_only = gated[:4] if f"K{r}" in inter else []
            for k, p in enumerate(payers):
                budget = rng.lognormvariate(4.6, 0.4)
                via = collections.defaultdict(float)
                if f"T{r}" in inter and k < 2:                # captive payers of the toll booth
                    via[f"T{r}"] += budget * rng.uniform(0.92, 0.99)
                    for d in rng.sample(open_d, 2):
                        g.pay(period, p, d, budget * 0.02)
                    budget = 0.0
                elif f"K{r}" in inter and k >= 4:             # payers who need the gatekeeper's doers
                    via[f"K{r}"] += budget * rng.uniform(0.90, 0.98)
                    budget *= 0.05
                direct = budget * rng.uniform(0.30, 0.45)
                for d in rng.sample(open_d, 6):
                    g.pay(period, p, d, direct / 6)
                rest = budget - direct
                via[honest[2]] += rest * 0.65                 # the capital-heavy intermediary is also the big one
                via[rng.choice(honest[:2])] += rest * 0.35
                for v, x in via.items():
                    g.pay(period, p, v, x)
        for r, (payers, open_d, gated, inter) in plan.items():
            ins, _ = g.view(period)
            for v, (kind, cut) in inter.items():
                got = sum(ins.get(v, {}).values())
                if got <= 0:
                    continue
                onward = got * (1.0 - cut * rng.uniform(0.9, 1.1))
                if kind == "toll":
                    targets = rng.sample(open_d, 8)
                elif kind == "gate":
                    targets = gated[:4]
                else:
                    pool = gated[4:] if f"K{r}" in inter else gated
                    targets = rng.sample(pool, 5) + rng.sample(open_d, 1)
                weights = [rng.uniform(0.5, 1.5) * (0.3 if kind == "honest" and t in open_d else 1.0) for t in targets]
                for t, w in zip(targets, weights):
                    g.pay(period, v, t, onward * w / sum(weights))
    return g, truth


def run(seeds=range(500, 520), out_path="results/flow_world_v0.26.json"):
    names = ("four_readings", "slime_mold_overuse_x_excess_take", "share_kept", "money_kept")
    aucs, tops = collections.defaultdict(list), collections.defaultdict(list)
    gate_rank = collections.defaultdict(list)
    for seed in seeds:
        g, truth = make_flow_world(seed)
        s, ov = scores(g), overuse(g)
        methods = {"four_readings": {v: s[v]["score"] for v in s},
                   "slime_mold_overuse_x_excess_take": {v: ov.get(v, 0.0) * s[v]["excess_take"] for v in s},
                   "share_kept": {v: s[v]["take"] for v in s},
                   "money_kept": {v: s[v]["take"] * s[v]["inflow"] for v in s}}
        judged = [v for v in s if truth[v] != "gate"]
        labels = [truth[v] == "toll" for v in judged]
        k = sum(labels)
        for n in names:
            sc = methods[n]
            aucs[n].append(auc([sc[v] for v in judged], labels))
            order = sorted(judged, key=lambda v: -sc[v])
            tops[n].append(sum(truth[v] == "toll" for v in order[:k]) / k)
            everyone = sorted(s, key=lambda v: -sc[v])
            gate_rank[n] += [everyone.index(v) + 1 for v in s if truth[v] == "gate"]
    res = {"worlds": len(list(seeds)), "intermediaries_per_world": len(s), "toll_booths_per_world": 6, "gatekeepers_per_world": 3}
    for n in names:
        res[n] = {"auc": round(st.mean(aucs[n]), 3), "toll_booths_in_top_6": round(st.mean(tops[n]), 3),
                  "median_rank_of_gatekeepers": st.median(gate_rank[n])}
        print(f"{n:34s} {res[n]}")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    json.dump(res, open(out_path, "w"), indent=1)
    return res


if __name__ == "__main__":
    run()
