"""The tolerance gate: what the swarm may do on its own.

The swarm can only HOLD a payment, which is reversible. A person confirms or releases.
The gate also limits how much of people's attention the swarm may spend per day, so a
noisy swarm cannot stall the business. That cap is the brake on autoimmunity.
"""
from __future__ import annotations

from .model import ALLOW, HOLD


class ToleranceGate:
    def __init__(self, theta: float = 0.60, capacity_per_day: int = 15, theta_over_capacity: float = 0.90):
        self.theta = theta
        self.capacity = capacity_per_day
        self.theta_over = theta_over_capacity
        self.used = {}

    def decide(self, risk: float, day: int) -> str:
        over = self.used.get(day, 0) >= self.capacity
        if risk >= (self.theta_over if over else self.theta):
            self.used[day] = self.used.get(day, 0) + 1
            return HOLD
        return ALLOW


class StaticRules:
    """Baseline: a fixed control checklist, the kind a finance team writes down."""

    name = "static rules"

    def __init__(self):
        self.seen = set()
        self.agent_seen = set()

    def assess_and_decide(self, o) -> str:
        new = o.payee not in self.seen
        if o.channel in ("voice", "video") and not o.callback_verified:
            return HOLD
        if new and o.amount >= 25_000:
            return HOLD
        if o.channel == "agent" and o.context_trust == "untrusted":
            return HOLD
        return ALLOW

    def record(self, o):
        self.seen.add(o.payee)
