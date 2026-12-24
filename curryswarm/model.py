"""Core data model: events that flow through a system, and what a cell is allowed to see."""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any

APPROVAL_THRESHOLD = 10_000.0  # payments under this need one approver in the made-up company


@dataclass(frozen=True)
class Obs:
    """What the swarm observes. It never carries ground truth."""

    t: float                 # day + hour / 24
    kind: str                # payment | bank_change | onboard
    payee: str = ""
    amount: float = 0.0
    channel: str = "invoice"  # invoice | payroll | email | voice | video | agent
    requester: str = ""
    urgent: bool = False
    callback_verified: bool = True
    context_trust: str = "trusted"   # for agent payments: trusted | untrusted
    attrs: tuple = ()        # sorted (key, value) pairs

    def attr(self, key: str, default: Any = None) -> Any:
        for k, v in self.attrs:
            if k == key:
                return v
        return default

    @property
    def day(self) -> int:
        return int(self.t)

    @property
    def hour(self) -> float:
        return (self.t - int(self.t)) * 24.0


@dataclass
class Event:
    """A simulator event: an observation plus hidden ground truth."""

    t: float
    kind: str
    payee: str = ""
    amount: float = 0.0
    channel: str = "invoice"
    requester: str = ""
    urgent: bool = False
    callback_verified: bool = True
    context_trust: str = "trusted"
    attrs: dict = field(default_factory=dict)
    truth: str = "legit"     # "legit" or the fraud scenario name. Hidden from the swarm.
    case: str = ""           # fraud case id. Hidden from the swarm.

    def observe(self) -> Obs:
        return Obs(
            t=self.t, kind=self.kind, payee=self.payee, amount=self.amount,
            channel=self.channel, requester=self.requester, urgent=self.urgent,
            callback_verified=self.callback_verified, context_trust=self.context_trust,
            attrs=tuple(sorted(self.attrs.items())),
        )

    @property
    def is_fraud(self) -> bool:
        return self.truth != "legit"

    def to_dict(self) -> dict:
        return asdict(self)


ALLOW = "allow"
HOLD = "hold"
