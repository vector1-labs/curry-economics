"""What happens when fitness ignores self-damage entirely?

This is the stress test of the constitution. Fitness = fraud money saved share only.
In v0.2 (ten cases, no replay) both arms drifted to about 7% of legitimate payments held.
In v0.3 the guarded arm must also keep the sealed replay under its hold-rate cap.
Run from the repo root:  python experiments/no_penalty.py   (needs results/coevolve_v0.2.json)
"""
import json, random, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from curryswarm import constitution
from curryswarm.evolve import evolve_swarm, make_worlds, score_genome
from curryswarm.world import NAIVE_TACTICS

T0 = time.time()
bred = json.load(open("results/coevolve_v0.2.json"))["bred_tactics"]
sets = [NAIVE_TACTICS, bred]
train, test = make_worlds(range(0, 5), sets), make_worlds(range(100, 110), sets)
final = make_worlds(range(200, 220), sets)
out = {}
for guarded in (True, False):
    name = "guarded" if guarded else "unguarded"
    out[name] = []
    for rep in range(2):
        best, hist, trials, refused = evolve_swarm(train, test, guarded=guarded, pop=10, gens=10, penalty=0.0, rng=random.Random(50 + rep))
        f = score_genome(best, final)
        failed = constitution.run_tests(best)
        out[name].append(dict(final=f, trials=trials, refused=refused, failed_standing_tests=failed, genome=best,
                              history=[(h["gen"], h["saved"], h["legit_held"]) for h in hist]))
        print(f"[{time.time()-T0:5.0f}s] {name} rep {rep}: saved {f['saved']:.3f} legit_held {f['legit_held']:.4f} reviews/day {f['reviews_per_day']:.2f} "
              f"refused {refused} failed_tests {len(failed)}", flush=True)
json.dump(out, open("results/no_penalty_v0.3.json", "w"), indent=1)
print("done")
