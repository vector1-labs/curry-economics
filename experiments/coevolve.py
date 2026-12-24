"""The v0.2 experiment: breed attackers, then evolve the swarm with and without the constitution.

Run from the repo root:  python experiments/coevolve.py
Writes results/coevolve_v0.2.json. Takes several minutes on two cores.
"""
from __future__ import annotations

import json
import random
import statistics as st
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from curryswarm import constitution
from curryswarm.evolve import breed_attackers, evolve_swarm, make_worlds, score_genome
from curryswarm.swarm import DEFAULT_GENOME
from curryswarm.world import NAIVE_TACTICS

T0 = time.time()
PENALTY = 5.0            # fitness = fraud money saved share - PENALTY * legitimate payments held share
REPS = 3                 # independent evolution runs per arm
ATT_SEEDS = range(300, 304)
TRAIN_SEEDS = range(0, 5)
TEST_SEEDS = range(100, 110)
FINAL_SEEDS = range(200, 220)
FRESH_ATT_SEEDS = range(400, 404)
out = dict(penalty=PENALTY, reps=REPS, trials={})


def log(msg):
    print(f"[{time.time() - T0:6.0f}s] {msg}", flush=True)


# 1. Breed attackers against the hand-written v0.1 swarm.
bred, taken, n = breed_attackers(DEFAULT_GENOME, ATT_SEEDS, pop=8, gens=6, rng=random.Random(1))
out["trials"]["attackers_vs_default"] = n
out["bred_tactics"] = bred
out["money_taken_per_run_vs_default"] = {k: round(v) for k, v in taken.items()}
log(f"bred attackers ({n} tactics tried)")
for sc, t in bred.items():
    log(f"  {sc}: {t}  takes ${taken[sc]:,.0f} per run")

tactic_sets = [NAIVE_TACTICS, bred]
final_naive = make_worlds(FINAL_SEEDS, [NAIVE_TACTICS])
final_bred = make_worlds(FINAL_SEEDS, [bred])
out["default"] = dict(vs_naive=score_genome(DEFAULT_GENOME, final_naive), vs_bred=score_genome(DEFAULT_GENOME, final_bred))
log(f"default swarm on fresh seeds: {out['default']}")

# 2. Evolve the swarm against naive plus bred attackers, with and without the constitution.
train = make_worlds(TRAIN_SEEDS, tactic_sets)
test = make_worlds(TEST_SEEDS, tactic_sets)
arms = {}
for guarded in (True, False):
    name = "guarded" if guarded else "unguarded"
    arms[name] = []
    for rep in range(REPS):
        best, hist, trials, refused = evolve_swarm(train, test, guarded=guarded, pop=10, gens=10, penalty=PENALTY, rng=random.Random(10 + rep))
        final = dict(vs_naive=score_genome(best, final_naive), vs_bred=score_genome(best, final_bred),
                     failed_standing_tests=constitution.run_tests(best))
        arms[name].append(dict(genome=best, history=hist, trials=trials, refused=refused, final=final))
        log(f"{name} rep {rep}: {trials} genomes tried, {refused} refused; final vs bred {final['vs_bred']}; "
            f"fails {len(final['failed_standing_tests'])} standing tests")
out["arms"] = arms
out["trials"]["swarm_genomes_per_run"] = arms["guarded"][0]["trials"]

# 3. The real test: breed fresh attackers against the evolved guarded swarm, on new seeds.
champion = max(arms["guarded"], key=lambda a: a["final"]["vs_bred"]["saved"] - PENALTY * a["final"]["vs_bred"]["legit_held"])["genome"]
fresh, fresh_taken, n = breed_attackers(champion, FRESH_ATT_SEEDS, pop=8, gens=6, rng=random.Random(2))
out["trials"]["attackers_vs_champion"] = n
out["champion_genome"] = champion
out["fresh_tactics"] = fresh
out["money_taken_per_run_vs_champion"] = {k: round(v) for k, v in fresh_taken.items()}
final_fresh = make_worlds(FINAL_SEEDS, [fresh])
out["champion_vs_fresh"] = score_genome(champion, final_fresh)
out["default_vs_fresh"] = score_genome(DEFAULT_GENOME, final_fresh)
log(f"fresh attackers vs champion ({n} tactics tried): champion {out['champion_vs_fresh']}")


def summarize(name):
    rows = arms[name]
    f = lambda key, sub: [r["final"][key][sub] for r in rows]
    return dict(saved_vs_naive=st.mean(f("vs_naive", "saved")), saved_vs_bred=st.mean(f("vs_bred", "saved")),
                legit_held_vs_naive=st.mean(f("vs_naive", "legit_held")), legit_held_vs_bred=st.mean(f("vs_bred", "legit_held")),
                legit_held_range=[min(f("vs_bred", "legit_held")), max(f("vs_bred", "legit_held"))],
                reviews_per_day=st.mean(f("vs_bred", "reviews_per_day")),
                runs_failing_standing_tests=sum(1 for r in rows if r["final"]["failed_standing_tests"]))


out["summary"] = {k: summarize(k) for k in arms}
Path("results").mkdir(exist_ok=True)
json.dump(out, open("results/coevolve_v0.2.json", "w"), indent=1, default=str)
log("summary: " + json.dumps(out["summary"], indent=1))
log("done")
