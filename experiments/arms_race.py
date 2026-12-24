"""The arms race: three rounds of attacker breeding, two rounds of guarded swarm evolution.

The headline number is money saved against attackers bred for the final swarm, on fresh seeds.
Run from the repo root:  python experiments/arms_race.py   (about 15 minutes on two cores)
"""
import json, random, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from curryswarm import constitution
from curryswarm.evolve import breed_attackers, evolve_swarm, make_worlds, score_genome
from curryswarm.swarm import DEFAULT_GENOME
from curryswarm.world import NAIVE_TACTICS

T0 = time.time()
PENALTY = 5.0
FINAL = range(200, 220)
out = dict(penalty=PENALTY, rounds=[], trials=dict(tactics=0, genomes=0))


def log(m):
    print(f"[{time.time()-T0:5.0f}s] {m}", flush=True)


def final_score(genome, tactics):
    """Aggregate score on fresh seeds, plus dollars lost per run by scenario on those same seeds."""
    from curryswarm.engine import run
    worlds = make_worlds(FINAL, [tactics])
    rs = [run(w, "swarm", genome=genome) for w in worlds]
    n = len(rs)
    lost = {}
    for r in rs:
        for sc, b in r["by_scenario"].items():
            lost[sc] = lost.get(sc, 0.0) + b["lost_usd"] / n
    return dict(saved=sum(r["fraud_saved_share"] for r in rs) / n, legit_held=sum(r["legit_held_share"] for r in rs) / n,
                reviews_per_day=sum(r["reviews_per_day"] for r in rs) / n, lost_per_run_by_scenario={k: round(v) for k, v in lost.items()})


swarm, hall = dict(DEFAULT_GENOME), [NAIVE_TACTICS]
out["vs_careless"] = final_score(swarm, NAIVE_TACTICS)
log(f"hand-written vs careless: {out['vs_careless']}")
for rnd in range(3):
    tactics, taken, n = breed_attackers(swarm, range(300 + 10 * rnd, 304 + 10 * rnd), pop=8, gens=6, rng=random.Random(20 + rnd))
    out["trials"]["tactics"] += n
    score = final_score(swarm, tactics)
    row = dict(round=rnd, swarm=("hand-written v0.4" if rnd == 0 else f"evolved {rnd}"), tactics=tactics,
               money_taken_per_run={k: round(v) for k, v in taken.items()}, score_vs_attackers_bred_for_it=score,
               score_vs_careless=final_score(swarm, NAIVE_TACTICS), genome=dict(swarm),
               failed_standing_tests=constitution.run_tests(swarm))
    out["rounds"].append(row)
    log(f"round {rnd}: {row['swarm']} vs attackers bred for it: {score}")
    for sc, t in tactics.items():
        log(f"   {sc}: ${taken[sc]:>9,.0f} per run  {t}")
    hall.append(tactics)
    if rnd < 2:
        train, test = make_worlds(range(0, 5), hall), make_worlds(range(100, 105), hall)
        swarm, hist, trials, refused = evolve_swarm(train, test, guarded=True, pop=10, gens=10, penalty=PENALTY,
                                                    rng=random.Random(30 + rnd), start=swarm)
        out["trials"]["genomes"] += trials
        row["evolution_after"] = dict(trials=trials, refused=refused, history=hist)
        log(f"   evolved swarm {rnd + 1}: {trials} genomes tried, {refused} refused by the constitution")
    json.dump(out, open("results/arms_race_v0.4.json", "w"), indent=1, default=str)
log(f"trials: {out['trials']}")
log("done")
