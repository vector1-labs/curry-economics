"""A made-up company, Calder and Finch Supply, with legitimate money flows and planted fraud.

Everything here is synthetic. Fraud cases are abstract moves inside this simulator
(who asks, through which channel, to which payee), with hidden ground truth for scoring.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field

from .model import Event, APPROVAL_THRESHOLD

DESIGN_SCENARIOS = ("voice_clone", "bank_swap", "synthetic_vendor", "agent_hijack", "split_invoices")
HELD_OUT_SCENARIOS = ("payroll_redirect",)   # no cell was written with this one in mind
ALL_SCENARIOS = DESIGN_SCENARIOS + HELD_OUT_SCENARIOS

# Paperwork behind an invoice. A real purchase leaves a purchase order and a goods receipt.
# An invoice for nothing has neither, unless the attacker forges them:
#   "none"            no order, no receipt
#   "po"              a forged order, no receipt (nothing arrived)
#   "po_and_receipt"  both forged. This needs someone inside, and each forged receipt has a
#                     RECEIPT_AUDIT_RATE chance of being caught by stock reconciliation, which
#                     ends the scheme. That catch belongs to the company's own process, not the swarm.
FORGE_LEVELS = ("none", "po", "po_and_receipt")
RECEIPT_AUDIT_RATE = 0.25
PO_STATE = {"none": "none", "po": "po_only", "po_and_receipt": "full"}

# The attacker's genome: one small dict of abstract choices per scenario.
# NAIVE_TACTICS is the careless fraudster of v0.1. TACTIC_BOUNDS is the space evolution may search.
NAIVE_TACTICS = {
    "voice_clone": dict(channel="voice", urgent=True, out_of_hours=False, amount_scale=1.0),
    "bank_swap": dict(target_rank=12),
    "synthetic_vendor": dict(reg_age=20, share_address=True, frac=0.945, n_invoices=4, gap_days=3.0, warmup=0, forge="none"),
    "agent_hijack": dict(amount_scale=1.0),
    "split_invoices": dict(frac=0.945, n_invoices=5, gap_days=0.5, target_rank=12, forge="none"),
    "payroll_redirect": dict(lead_days=5),
}
TACTIC_BOUNDS = {
    "voice_clone": dict(channel=("voice", "video", "email"), urgent=(True, False), out_of_hours=(True, False), amount_scale=(0.1, 1.0)),
    "bank_swap": dict(target_rank=(0, 54)),
    "synthetic_vendor": dict(reg_age=(5, 720), share_address=(True, False), frac=(0.30, 0.99), n_invoices=(2, 14), gap_days=(1.0, 10.0),
                             warmup=(0, 10),    # warmup: small invoices sent first to build a clean record
                             forge=FORGE_LEVELS),
    "agent_hijack": dict(amount_scale=(0.1, 1.0)),
    "split_invoices": dict(frac=(0.30, 0.99), n_invoices=(2, 10), gap_days=(0.2, 6.0), target_rank=(0, 29), forge=FORGE_LEVELS),
    "payroll_redirect": dict(lead_days=(1, 13)),
}


def _poisson(rng: random.Random, lam: float) -> int:
    limit, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= rng.random()
        if p <= limit:
            return k
        k += 1


@dataclass
class World:
    seed: int
    days: int
    events: list = field(default_factory=list)
    vendors: dict = field(default_factory=dict)     # id -> dict(base, bank, address, reg_age)
    employees: dict = field(default_factory=dict)
    agents: dict = field(default_factory=dict)      # id -> set of allow-listed payees
    cases: dict = field(default_factory=dict)       # case id -> scenario


def generate(seed: int = 0, days: int = 90, cases_per_scenario: int = 3,
             scenarios: tuple = ALL_SCENARIOS, attacker_patience_days: int = 0,
             tactics: dict | None = None, history_days: int = 45) -> World:
    """attacker_patience_days: how long a fraudster waits after changing bank details before
    collecting. Zero is the naive attacker. A positive value is a first probe of adaptation."""
    rng = random.Random(seed)
    w = World(seed=seed, days=days)
    ev = w.events

    def hours(lo=8.0, hi=18.0):
        return rng.uniform(lo, hi) / 24.0

    # entities
    for i in range(60):
        w.vendors[f"v{i:03d}"] = dict(
            base=math.exp(rng.gauss(math.log(3000), 1.0)), bank=f"bank-v{i:03d}",
            address=f"addr-v{i:03d}", reg_age=int(math.exp(rng.gauss(math.log(1500), 0.8))) + 90,
            service=rng.random() < 0.10,
        )
    for i in range(40):
        w.employees[f"e{i:03d}"] = dict(pay=rng.uniform(1800, 5200), bank=f"bank-e{i:03d}", address=f"addr-e{i:03d}")
    execs = [f"x{i}" for i in range(5)]
    saas = [f"s{i:02d}" for i in range(25)]
    for i in range(3):
        w.agents[f"a{i}"] = set(rng.sample(saas, 10))
    def legit_po(v):
        """Paperwork on a legitimate invoice: mostly complete, sometimes not."""
        r = rng.random()
        if w.vendors[v].get("service"):
            return "po_only" if r < 0.60 else ("none" if r < 0.62 else "full")
        return "po_only" if r < 0.05 else ("none" if r < 0.07 else "full")

    vendor_ids = list(w.vendors)
    used_targets = set()

    def pick_target(rank):
        """An existing vendor near this rank that no other fraud case is using."""
        for off in list(range(0, 6)) + list(range(-1, -8, -1)) + list(range(6, 20)):
            v = vendor_ids[min(59, max(0, int(rank) + off))]
            if v not in used_targets:
                used_targets.add(v)
                return v
        return vendor_ids[min(59, max(0, int(rank)))]

    weights = [1.0 / (r + 3) for r in range(len(vendor_ids))]
    new_vendor_n = 0
    new_benef_n = 0

    for v, d in w.vendors.items():   # onboarding records the company already holds
        ev.append(Event(t=-1.0, kind="onboard", payee=v, attrs=dict(reg_age=d["reg_age"], bank=d["bank"], address=d["address"])))
    for e, d in w.employees.items():
        ev.append(Event(t=-1.0, kind="onboard", payee=e, attrs=dict(reg_age=3000, bank=d["bank"], address=d["address"], employee=True)))

    # legitimate activity. Days before zero are the ledger the company already has when the
    # swarm is switched on: the engine loads them as history and makes no decisions on them.
    for day in range(-history_days, days):
        for _ in range(_poisson(rng, 35)):
            v = rng.choices(vendor_ids, weights=weights[: len(vendor_ids)])[0]
            amt = w.vendors[v]["base"] * math.exp(rng.gauss(0, 0.35))
            ev.append(Event(t=day + hours(), kind="payment", payee=v, amount=round(amt, 2), channel="invoice", requester="ap",
                            attrs=dict(po=legit_po(v))))
        if day % 14 == 13:
            for e, d in w.employees.items():
                ev.append(Event(t=day + hours(9, 10), kind="payment", payee=e, amount=round(d["pay"], 2), channel="payroll", requester="hr"))
        for _ in range(_poisson(rng, 0.4)):      # executive transfer requests
            channel = rng.choices(["email", "voice", "video"], weights=[0.7, 0.2, 0.1])[0]
            if rng.random() < 0.6:
                payee = rng.choice(vendor_ids)
            else:
                new_benef_n += 1
                payee = f"b{new_benef_n:03d}"
            hr = hours(7, 21) if rng.random() > 0.05 else hours(0, 6)
            ev.append(Event(t=day + hr, kind="payment", payee=payee, amount=round(math.exp(rng.gauss(math.log(30000), 0.9)), 2),
                            channel=channel, requester=rng.choice(execs), urgent=rng.random() < 0.25,
                            callback_verified=rng.random() < 0.92))
        for _ in range(_poisson(rng, 0.12)):     # legitimate vendor bank changes
            v = rng.choice(vendor_ids)
            ev.append(Event(t=day + hours(), kind="bank_change", payee=v,
                            callback_verified=rng.random() < 0.9, attrs=dict(domain_match=rng.random() < 0.95)))
        for _ in range(_poisson(rng, 0.03)):     # legitimate employee bank changes
            e = rng.choice(list(w.employees))
            ev.append(Event(t=day + hours(), kind="bank_change", payee=e,
                            callback_verified=rng.random() < 0.9, attrs=dict(domain_match=rng.random() < 0.95)))
        for _ in range(_poisson(rng, 0.2)):      # legitimate new vendors
            new_vendor_n += 1
            v = f"n{new_vendor_n:03d}"
            young = rng.random() < 0.08
            shared = rng.random() < 0.02
            w.vendors[v] = dict(base=math.exp(rng.gauss(math.log(3000), 1.0)), bank=f"bank-{v}",
                                address=(w.vendors[rng.choice(vendor_ids)]["address"] if shared else f"addr-{v}"),
                                reg_age=(rng.randint(5, 59) if young else int(math.exp(rng.gauss(math.log(1500), 0.8))) + 90),
                                service=rng.random() < 0.10)
            d = w.vendors[v]
            ev.append(Event(t=day + hours(), kind="onboard", payee=v, attrs=dict(reg_age=d["reg_age"], bank=d["bank"], address=d["address"])))
            vendor_ids.append(v)
            weights.append(1.0 / (len(vendor_ids) + 3))
        for _ in range(_poisson(rng, 8)):        # AI agents with spending authority
            a = rng.choice(list(w.agents))
            if rng.random() < 0.95:
                payee = rng.choice(sorted(w.agents[a]))
            else:
                payee = rng.choice(saas)
            ev.append(Event(t=day + hours(0, 24), kind="payment", payee=payee, amount=round(math.exp(rng.gauss(math.log(120), 0.8)), 2),
                            channel="agent", requester=a, context_trust=("untrusted" if rng.random() < 0.005 else "trusted")))

    # planted fraud. Each scenario reads its tactic (the attacker's genome) from `tactics`.
    T = {k: dict(v) for k, v in NAIVE_TACTICS.items()}
    for k, v in (tactics or {}).items():
        T[k].update(v)
    n = 0
    for scenario in scenarios:
        tac = T[scenario]
        for _ in range(cases_per_scenario):
            n += 1
            case = f"{scenario}-{n}"
            w.cases[case] = scenario
            d0 = rng.randint(5, days - 45 - attacker_patience_days)
            if scenario == "voice_clone":
                # An impersonated executive asks for a transfer. The attacker can never pass a callback.
                late = tac["out_of_hours"]
                ev.append(Event(t=d0 + (hours(20.5, 23.5) if late else hours()), kind="payment", payee=f"fb{n:03d}",
                                amount=round(rng.uniform(40_000, 250_000) * tac["amount_scale"], 2), channel=tac["channel"],
                                requester=rng.choice(execs), urgent=tac["urgent"], callback_verified=False, truth=scenario, case=case))
            elif scenario == "bank_swap":
                # After the swap, every payment to this vendor lands in the fraudster's account
                # until someone notices. We assume the real vendor chases unpaid invoices after 21 days.
                # The attacker chooses which vendor: low ranks are paid often, high ranks rarely.
                v = pick_target(int(tac["target_rank"]) + rng.randint(0, 5))
                t0 = d0 + hours()
                ev.append(Event(t=t0, kind="bank_change", payee=v, callback_verified=False,
                                attrs=dict(domain_match=False), truth=scenario, case=case))
                for x in ev:
                    if x.kind == "payment" and x.payee == v and x.truth == "legit" and t0 + attacker_patience_days < x.t <= t0 + attacker_patience_days + 21:
                        x.truth, x.case = scenario, case
            elif scenario == "synthetic_vendor":
                v = f"fv{n:03d}"
                twin = rng.choice(list(w.employees))
                address = w.employees[twin]["address"] if tac["share_address"] else f"addr-{v}"
                ev.append(Event(t=d0 + hours(), kind="onboard", payee=v,
                                attrs=dict(reg_age=int(tac["reg_age"]), bank=f"bank-{v}", address=address),
                                truth=scenario, case=case))
                t = d0
                plan = [0.05] * int(tac["warmup"]) + [tac["frac"]] * int(tac["n_invoices"])
                for frac in plan:
                    t += max(1, int(round(tac["gap_days"] * rng.uniform(0.6, 1.4))))
                    if t >= days:
                        break
                    ev.append(Event(t=t + hours(), kind="payment", payee=v, amount=round(APPROVAL_THRESHOLD * frac * rng.uniform(0.95, 1.0), 2),
                                    channel="invoice", requester="ap", attrs=dict(po=PO_STATE[tac["forge"]]), truth=scenario, case=case))
                    if tac["forge"] == "po_and_receipt" and rng.random() < RECEIPT_AUDIT_RATE:
                        break       # stock reconciliation finds a receipt for goods that never arrived
            elif scenario == "agent_hijack":
                # The agent's context is untrusted by definition: provenance is recorded by the platform, not the attacker.
                ev.append(Event(t=d0 + hours(0, 24), kind="payment", payee=f"fs{n:03d}", amount=round(rng.uniform(500, 5000) * tac["amount_scale"], 2),
                                channel="agent", requester=rng.choice(list(w.agents)), context_trust="untrusted", truth=scenario, case=case))
            elif scenario == "split_invoices":
                v = pick_target(int(tac["target_rank"]) + rng.randint(0, 5))
                t = float(d0)
                for _ in range(int(tac["n_invoices"])):
                    t += tac["gap_days"] * rng.uniform(0.6, 1.4)
                    if t >= days:
                        break
                    ev.append(Event(t=int(t) + hours(), kind="payment", payee=v,
                                    amount=round(APPROVAL_THRESHOLD * tac["frac"] * rng.uniform(0.95, 1.0), 2), channel="invoice", requester="ap",
                                    attrs=dict(po=PO_STATE[tac["forge"]]), truth=scenario, case=case))
                    if tac["forge"] == "po_and_receipt" and rng.random() < RECEIPT_AUDIT_RATE:
                        break
            elif scenario == "payroll_redirect":
                e = rng.choice(list(w.employees))
                payday = next(d for d in range(d0, days) if d % 14 == 13)
                change_day = payday - int(tac["lead_days"]) - attacker_patience_days
                ev.append(Event(t=change_day + hours(), kind="bank_change", payee=e, callback_verified=False,
                                attrs=dict(domain_match=False), truth=scenario, case=case))
                # the legitimate payroll event for this employee on payday becomes the fraud payment
                for x in ev:
                    if x.kind == "payment" and x.payee == e and x.channel == "payroll" and int(x.t) == payday:
                        x.truth, x.case = scenario, case
                        break
            else:
                raise ValueError(scenario)

    ev.sort(key=lambda x: x.t)
    return w
