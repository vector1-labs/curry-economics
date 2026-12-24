"""Can evolution invent detectors? Two arms, each then attacked by tactics bred for it.

  C  start from the hand-written swarm and let evolution add grown cells (guarded by the constitution)
  D  switch every hand-written cell off and let evolution build a swarm from primitive features alone

Compare with the hand-written v0.4 swarm in results/arms_race_v0.4.json (87.5% saved against its own bred attackers).
Run from the repo root:  python experiments/composable.py C     (or D)
"""
import json, random, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from curryswarm import constitution
from curryswarm.engine import run
from curryswarm.evolve import breed_attackers, evolve_swarm, make_worlds
from curryswarm.swarm import DEFAULT_GENOME, describe_cell
from curryswarm.world import NAIVE_TACTICS

ARM = sys.argv[1] if len(sys.argv) > 1 else "C"
T0 = time.time()
FINAL = range(200, 220)
race = json.load(open("results/arms_race_v0.4.json"))
hall = [NAIVE_TACTICS, race["rounds"][0]["tactics"], race["rounds"][2]["tactics"]]


def log(m):
    print(f"[{time.time()-T0:5.0f}s] {m}", flush=True)


def final_score(genome, tactics):
    rs = [run(w, "swarm", genome=genome) for w in make_worlds(FINAL, [tactics])]
    n = len(rs)
    lost = {}
    for r in rs:
        for sc, b in r["by_scenario"].items():
            lost[sc] = lost.get(sc, 0.0) + b["lost_usd"] / n
    return dict(saved=sum(r["fraud_saved_share"] for r in rs) / n, legit_held=sum(r["legit_held_share"] for r in rs) / n,
                reviews_per_day=sum(r["reviews_per_day"] for r in rs) / n, lost_per_run_by_scenario={k: round(v) for k, v in lost.items()})


train, test = make_worlds(range(0, 4), hall), make_worlds(range(100, 104), hall)
if ARM == "C":
    start = dict(DEFAULT_GENOME)
    kw = dict(guarded=True, pop=14, gens=14, compose=True)
else:
    start = {k: (0.0 if k.startswith("w_") else v) for k, v in DEFAULT_GENOME.items()}
    kw = dict(guarded=False, pop=16, gens=20, compose=True, freeze_hand=True, test_penalty=0.05)
best, hist, trials, refused = evolve_swarm(train, test, penalty=5.0, rng=random.Random(70 if ARM == "C" else 71), start=start, **kw)
log(f"arm {ARM}: {trials} genomes tried, {refused} refused")
for h in hist:
    log(f"   gen {h['gen']:2d}: held-out saved {h['saved']:.3f} legit held {h['legit_held']:.4f}")
cells = [dict(weight=c["w"], rule=describe_cell(c)) for c in best.get("grown", [])]
for c in cells:
    log(f"   grown cell (weight {c['weight']}): {c['rule']}")
failed = constitution.run_tests(best)
log(f"   failed standing tests: {failed}")
tactics, taken, n = breed_attackers(best, range(330, 334), pop=8, gens=6, rng=random.Random(72 if ARM == "C" else 73))
out = dict(arm=ARM, genome=best, grown_cells=cells, history=hist, genomes_tried=trials, refused=refused, tactics_tried=n,
           failed_standing_tests=failed, vs_careless=final_score(best, NAIVE_TACTICS), vs_bred_for_it=final_score(best, tactics),
           vs_hall_round0=final_score(best, hall[1]), bred_tactics=tactics)
json.dump(out, open(f"results/composable_v0.5_{ARM}.json", "w"), indent=1, default=str)
log(f"vs careless: {out['vs_careless']}")
log(f"vs attackers bred for the hand-written swarm: {out['vs_hall_round0']}")
log(f"vs attackers bred for it: {out['vs_bred_for_it']}")
for sc, t in tactics.items():
    log(f"   {sc}: {t}")
log("done")
