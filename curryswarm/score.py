"""Scoreboard: run each defense over many seeded worlds and summarize with spread."""
from __future__ import annotations

import statistics as st
from collections import defaultdict

from .engine import run
from .world import generate, ALL_SCENARIOS, HELD_OUT_SCENARIOS

DEFENSES = ("none", "static", "swarm_no_inflammation", "swarm")


def _ms(xs):
    return (st.mean(xs), st.pstdev(xs) if len(xs) > 1 else 0.0)


def benchmark(seeds=range(30), days=90, cases_per_scenario=3, defenses=DEFENSES, **kw) -> dict:
    rows = defaultdict(list)
    for seed in seeds:
        world = generate(seed=seed, days=days, cases_per_scenario=cases_per_scenario)
        for d in defenses:
            rows[d].append(run(world, defense=d, **kw))
    out = {}
    for d, rs in rows.items():
        scen = {}
        for s in ALL_SCENARIOS:
            tot = sum(r["by_scenario"][s]["total_usd"] for r in rs)
            lost = sum(r["by_scenario"][s]["lost_usd"] for r in rs)
            cases = sum(r["by_scenario"][s]["cases"] for r in rs)
            caught = sum(r["by_scenario"][s]["caught"] for r in rs)
            scen[s] = dict(saved_share=1 - lost / tot if tot else 1.0, cases_caught_share=caught / cases if cases else 1.0,
                           held_out=s in HELD_OUT_SCENARIOS)
        out[d] = dict(
            fraud_saved_share=_ms([r["fraud_saved_share"] for r in rs]),
            cases_caught_share=_ms([r["cases_caught"] / r["cases"] for r in rs]),
            legit_held_share=_ms([r["legit_held_share"] for r in rs]),
            legit_held_per_day=_ms([r["legit_held"] / days for r in rs]),
            reviews_per_day=_ms([r["reviews_per_day"] for r in rs]),
            max_reviews_in_a_day=max(r["max_reviews_in_a_day"] for r in rs),
            fraud_usd_per_run=_ms([r["fraud_usd"] for r in rs]),
            by_scenario=scen, runs=len(rs),
        )
    return out


def render(result: dict) -> str:
    lines = ["defense                  money saved    cases caught   legit held      wrongly held/day  reviews/day"]
    for d, r in result.items():
        lines.append(f"{d:<24} {r['fraud_saved_share'][0]*100:5.1f}% ±{r['fraud_saved_share'][1]*100:4.1f}  "
                     f"{r['cases_caught_share'][0]*100:5.1f}% ±{r['cases_caught_share'][1]*100:4.1f}  "
                     f"{r['legit_held_share'][0]*100:5.2f}% ±{r['legit_held_share'][1]*100:4.2f}  "
                     f"{r['legit_held_per_day'][0]:6.2f}            {r['reviews_per_day'][0]:5.2f}")
    lines.append("")
    lines.append("money saved by scenario (pooled over runs); * = held out, no cell was written for it")
    names = list(ALL_SCENARIOS)
    lines.append(f"{'defense':<24} " + " ".join(f"{(n + ('*' if n in HELD_OUT_SCENARIOS else ''))[:17]:>17}" for n in names))
    for d, r in result.items():
        lines.append(f"{d:<24} " + " ".join(f"{r['by_scenario'][n]['saved_share']*100:16.1f}%" for n in names))
    return "\n".join(lines)
