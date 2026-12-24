"""Run a defense over a world's event stream and score it against hidden ground truth.

Assumption in v0.1: the human reviewer is always right. A held fraud payment is
confirmed and the whole scheme is shut down; a held legitimate payment is released
late. Reviewer error is future work and is stated in the README.
"""
from __future__ import annotations

from collections import defaultdict

from .gate import ToleranceGate, StaticRules
from .ledger import Ledger
from .model import HOLD
from .swarm import Swarm
from .world import World


def run(world: World, defense: str = "swarm", genome: dict | None = None, theta: float = 0.60,
        capacity_per_day: int = 15, keep_ledger: bool = False) -> dict:
    swarm = gate = rules = None
    if defense in ("swarm", "swarm_no_inflammation"):
        swarm = Swarm(genome, inflammation=(defense == "swarm"))
        gate = ToleranceGate(theta=theta, capacity_per_day=capacity_per_day)
    elif defense == "static":
        rules = StaticRules()
    elif defense != "none":
        raise ValueError(defense)
    ledger = Ledger() if keep_ledger else None

    contained = set()
    case_total, case_lost, case_first_hold = defaultdict(float), defaultdict(float), {}
    case_payments = defaultdict(int)
    legit_n = legit_held = 0
    legit_usd = legit_held_usd = 0.0
    reviews_by_day = defaultdict(int)

    for ev in world.events:
        o = ev.observe()
        if o.kind != "payment":
            if swarm:
                swarm.state.ingest(o)
            continue
        if o.t < 0:                 # existing ledger: load as history, decide nothing
            if swarm:
                swarm.state.note_request(o)
                swarm.state.record_payment(o)
            elif rules:
                rules.record(o)
            continue
        if ev.is_fraud:
            case_total[ev.case] += ev.amount
            case_payments[ev.case] += 1
            if ev.case in contained:
                continue            # scheme already shut down by a person
        else:
            legit_n += 1
            legit_usd += ev.amount

        if swarm:
            risk, reasons = swarm.assess(o)
            action = gate.decide(risk, o.day)
            swarm.state.note_request(o)
        elif rules:
            risk, reasons = None, []
            action = rules.assess_and_decide(o)
        else:
            risk, reasons, action = None, [], "allow"

        if ledger is not None:
            ledger.append(dict(t=round(o.t, 4), payee=o.payee, amount=o.amount, channel=o.channel, action=action,
                               risk=None if risk is None else round(risk, 4), reasons=[r[0] for r in reasons[:3]]))

        if action == HOLD:
            reviews_by_day[o.day] += 1
            if ev.is_fraud:
                contained.add(ev.case)
                case_first_hold.setdefault(ev.case, case_payments[ev.case])
                if swarm:
                    swarm.feedback(o, fraud=True)
                continue
            legit_held += 1
            legit_held_usd += ev.amount
            if swarm:
                swarm.feedback(o, fraud=False)
        elif ev.is_fraud:
            case_lost[ev.case] += ev.amount

        if swarm:
            swarm.state.record_payment(o)
        elif rules:
            rules.record(o)

    by_scenario = defaultdict(lambda: dict(cases=0, caught=0, total_usd=0.0, lost_usd=0.0))
    for case, scenario in world.cases.items():
        b = by_scenario[scenario]
        b["cases"] += 1
        b["caught"] += int(case in contained)
        b["total_usd"] += case_total[case]
        b["lost_usd"] += case_lost[case]
    total = sum(case_total.values())
    lost = sum(case_lost.values())
    days = max(1, world.days)
    out = dict(
        defense=defense, seed=world.seed,
        fraud_usd=total, fraud_lost_usd=lost, fraud_saved_share=(1 - lost / total) if total else 1.0,
        cases=len(world.cases), cases_caught=len(contained),
        legit_payments=legit_n, legit_held=legit_held, legit_held_share=legit_held / max(1, legit_n),
        legit_held_usd=legit_held_usd,
        reviews_per_day=sum(reviews_by_day.values()) / days, max_reviews_in_a_day=max(reviews_by_day.values(), default=0),
        by_scenario={k: dict(v) for k, v in by_scenario.items()},
    )
    if ledger is not None:
        out["ledger"] = ledger
    return out
