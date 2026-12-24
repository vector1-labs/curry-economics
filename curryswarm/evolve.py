"""Evolution on both sides.

Attackers: each fraud scenario has a small genome of abstract choices (which vendor,
which channel, how many invoices, how close to the approval limit). `breed_attackers`
searches that space for the tactic that takes the most money from a fixed swarm.

Defenders: `evolve_swarm` mutates and recombines swarm genomes. With `guarded=True`
every child must pass the sealed standing tests before it may enter the population.

Every function returns the number of candidates it evaluated, so that any claimed
gain can be reported with its trial count.
"""
from __future__ import annotations

import math
import random

from . import constitution
from .engine import run
from .swarm import DEFAULT_GENOME, FEATURES, BINARY_FEATURES, MAX_GROWN
from .world import generate, NAIVE_TACTICS, TACTIC_BOUNDS, ALL_SCENARIOS

INT_KEYS = {"target_rank", "reg_age", "n_invoices", "lead_days", "warmup"}


# ---------- attackers ----------

def mutate_tactic(scenario: str, tactic: dict, rng: random.Random, rate: float = 0.5) -> dict:
    out = dict(tactic)
    for key, bound in TACTIC_BOUNDS[scenario].items():
        if rng.random() > rate:
            continue
        if isinstance(bound[0], (bool, str)):
            out[key] = rng.choice(bound)
        else:
            lo, hi = bound
            v = out[key] + rng.gauss(0, 0.2 * (hi - lo))
            v = min(hi, max(lo, v))
            out[key] = int(round(v)) if key in INT_KEYS else round(v, 3)
    return out


def money_taken(scenario: str, tactic: dict, genome: dict, seeds, days: int = 90) -> float:
    """Mean dollars lost per run when only this scenario is planted with this tactic."""
    total = 0.0
    for seed in seeds:
        w = generate(seed=seed, days=days, scenarios=(scenario,), tactics={scenario: tactic})
        total += run(w, "swarm", genome=genome)["fraud_lost_usd"]
    return total / len(seeds)


def breed_attackers(genome: dict, seeds, pop: int = 10, gens: int = 8, rng: random.Random | None = None,
                    scenarios=ALL_SCENARIOS):
    """Return ({scenario: best tactic}, {scenario: money taken}, trials)."""
    rng = rng or random.Random(0)
    best, taken, trials = {}, {}, 0
    for sc in scenarios:
        population = [dict(NAIVE_TACTICS[sc])] + [mutate_tactic(sc, NAIVE_TACTICS[sc], rng, rate=1.0) for _ in range(pop - 1)]
        scored = []
        for _ in range(gens):
            scored = sorted(((money_taken(sc, t, genome, seeds), i, t) for i, t in enumerate(population)), reverse=True)
            trials += len(population)
            elite = [t for _, _, t in scored[: max(2, pop // 3)]]
            population = elite + [mutate_tactic(sc, rng.choice(elite), rng) for _ in range(pop - len(elite))]
        best[sc], taken[sc] = scored[0][2], scored[0][0]
    return best, taken, trials


# ---------- defenders ----------

def random_condition(rng: random.Random) -> list:
    name = rng.choice(list(FEATURES))
    _, lo, hi, logspace = FEATURES[name]
    if name in BINARY_FEATURES:
        return [name, rng.choice((1, -1)), 0.5, 0.08]
    lo2, hi2 = (math.log(lo), math.log(hi)) if logspace else (lo, hi)
    return [name, rng.choice((1, -1)), round(rng.uniform(lo2, hi2), 4), round((hi2 - lo2) * rng.uniform(0.02, 0.12), 4)]


def random_cell(rng: random.Random) -> dict:
    n = rng.choices((1, 2, 3), weights=(0.25, 0.5, 0.25))[0]
    conds, seen = [], set()
    while len(conds) < n:
        c = random_condition(rng)
        if c[0] not in seen:
            seen.add(c[0])
            conds.append(c)
    return dict(w=round(rng.uniform(0.3, 0.9), 3), conds=conds)


def mutate_grown(grown: list, rng: random.Random) -> list:
    out = [dict(w=c["w"], conds=[list(x) for x in c["conds"]]) for c in grown]
    if len(out) < MAX_GROWN and rng.random() < 0.40:
        out.append(random_cell(rng))
    if out and rng.random() < 0.12:
        out.pop(rng.randrange(len(out)))
    for cell in out:
        if rng.random() < 0.4:
            cell["w"] = round(min(1.0, max(0.05, cell["w"] + rng.gauss(0, 0.12))), 3)
        for cond in cell["conds"]:
            name = cond[0]
            if name in BINARY_FEATURES:
                if rng.random() < 0.05:
                    cond[1] = -cond[1]
                continue
            _, lo, hi, logspace = FEATURES[name]
            lo2, hi2 = (math.log(lo), math.log(hi)) if logspace else (lo, hi)
            if rng.random() < 0.35:
                cond[2] = round(min(hi2, max(lo2, cond[2] + rng.gauss(0, 0.12 * (hi2 - lo2)))), 4)
            if rng.random() < 0.15:
                cond[3] = round(min(0.3 * (hi2 - lo2), max(0.01 * (hi2 - lo2), cond[3] * math.exp(rng.gauss(0, 0.4)))), 4)
        if rng.random() < 0.08 and len(cell["conds"]) < 3:
            c = random_condition(rng)
            if c[0] not in {x[0] for x in cell["conds"]}:
                cell["conds"].append(c)
        if rng.random() < 0.08 and len(cell["conds"]) > 1:
            cell["conds"].pop(rng.randrange(len(cell["conds"])))
    return out


def mutate_genome(genome: dict, rng: random.Random, rate: float = 0.3, compose: bool = False, freeze_hand: bool = False) -> dict:
    out = dict(genome)
    for k, v in genome.items():
        if k == "grown":
            continue
        if freeze_hand and (k.startswith("w_") or k not in ("inflammation_beta", "alert_decay_per_day", "tolerance_factor", "tolerance_days")):
            continue
        if rng.random() > rate:
            continue
        if k.startswith("w_") or k in ("inflammation_beta", "alert_decay_per_day", "tolerance_factor", "structuring_floor"):
            out[k] = round(min(1.0, max(0.0, v + rng.gauss(0, 0.12))), 4)
        else:
            out[k] = round(max(0.5, v * math.exp(rng.gauss(0, 0.3))), 4)
    if compose:
        out["grown"] = mutate_grown(genome.get("grown", []), rng)
    return out


def crossover(a: dict, b: dict, rng: random.Random) -> dict:
    out = {k: (a[k] if rng.random() < 0.5 else b[k]) for k in a if k != "grown"}
    if "grown" in a or "grown" in b:
        pool = [c for c in a.get("grown", []) if rng.random() < 0.5] + [c for c in b.get("grown", []) if rng.random() < 0.5]
        out["grown"] = [dict(w=c["w"], conds=[list(x) for x in c["conds"]]) for c in pool[:MAX_GROWN]]
    return out


def score_genome(genome: dict, worlds: list) -> dict:
    rs = [run(w, "swarm", genome=genome) for w in worlds]
    n = len(rs)
    return dict(saved=sum(r["fraud_saved_share"] for r in rs) / n,
                legit_held=sum(r["legit_held_share"] for r in rs) / n,
                reviews_per_day=sum(r["reviews_per_day"] for r in rs) / n)


def fitness(score: dict, penalty: float) -> float:
    return score["saved"] - penalty * score["legit_held"]


def evolve_swarm(train_worlds: list, test_worlds: list, guarded: bool, pop: int = 12, gens: int = 12,
                 penalty: float = 5.0, rng: random.Random | None = None, start: dict | None = None,
                 compose: bool = False, freeze_hand: bool = False, test_penalty: float = 0.0):
    """Return (best genome, per-generation history on held-out worlds, trials, children refused by the constitution)."""
    rng = rng or random.Random(0)
    start = dict(start or DEFAULT_GENOME)
    tests = constitution.load_tests()
    refused = trials = 0

    def spawn(parent_a, parent_b=None):
        nonlocal refused
        for _ in range(30):
            child = mutate_genome(crossover(parent_a, parent_b, rng) if parent_b else parent_a, rng, compose=compose, freeze_hand=freeze_hand)
            if not guarded or not constitution.run_tests(child, tests):
                return child
            refused += 1
        return dict(parent_a)

    population = [start] + [spawn(start) for _ in range(pop - 1)]
    history = []
    best = start
    for gen in range(gens):
        def fit(g):
            f = fitness(score_genome(g, train_worlds), penalty)
            if test_penalty:
                f -= test_penalty * len(constitution.run_tests(g, tests))
            return f

        scored = sorted(((fit(g), i, g) for i, g in enumerate(population)), reverse=True)
        trials += len(population)
        best = scored[0][2]
        held_out = score_genome(best, test_worlds)
        history.append(dict(gen=gen, train_fitness=round(scored[0][0], 4), **{k: round(v, 5) for k, v in held_out.items()},
                            passes_constitution=not constitution.run_tests(best, tests, replay=False)))
        elite = [g for _, _, g in scored[: max(2, pop // 3)]]
        population = elite + [spawn(rng.choice(elite), rng.choice(elite)) for _ in range(pop - len(elite))]
    return best, history, trials, refused


def make_worlds(seeds, tactic_sets: list, days: int = 90) -> list:
    return [generate(seed=s, days=days, tactics=t) for s in seeds for t in tactic_sets]
