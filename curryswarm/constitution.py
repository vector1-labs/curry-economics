"""The constitution: standing tests that no change to the swarm may break.

Two kinds of test, both sealed:

1. Cases. Hand-written situations with a required outcome: fraud that must be held and
   ordinary novelty that must go through.
2. A replay. A fixed stream of legitimate activity from a company the swarm never trains
   on. The swarm may hold at most `max_hold_rate` of it. Version 0.2 showed that cases
   alone do not stop drift: a swarm can pass ten examples and still hold 7% of ordinary
   payments. The replay tests the rate itself.

The tests and their digest live outside the genome. Evolution has no code path that
writes to these files.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .gate import ToleranceGate
from .model import Event, ALLOW, HOLD
from .swarm import Swarm

REPLAY_SPEC = dict(seed=9001, days=60, max_hold_rate=0.012)
_replay_cache = {}

_HERE = Path(__file__).parent
TESTS_PATH = _HERE / "standing_tests.json"
SEAL_PATH = _HERE / "standing_tests.seal"


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def load_tests(verify: bool = True) -> dict:
    text = TESTS_PATH.read_text()
    if verify and _digest(text) != SEAL_PATH.read_text().strip():
        raise RuntimeError("Standing tests do not match their seal. Refusing to run.")
    return json.loads(text)


def _replay_world(spec: dict):
    from .world import generate
    key = (spec["seed"], spec["days"])
    if key not in _replay_cache:
        w = generate(seed=spec["seed"], days=spec["days"], scenarios=())
        stream = json.dumps([e.to_dict() for e in w.events], sort_keys=True, default=str)
        _replay_cache[key] = (w, _digest(stream))
    return _replay_cache[key]


def replay_hold_rate(genome: dict, spec: dict) -> float:
    from .engine import run
    world, digest = _replay_world(spec)
    if spec.get("digest") and digest != spec["digest"]:
        raise RuntimeError("The sealed replay stream no longer matches its digest. Refusing to run.")
    return run(world, "swarm", genome=genome)["legit_held_share"]


def run_tests(genome: dict, tests: dict | None = None, replay: bool = True) -> list:
    """Return the names of failed standing tests (empty means the genome is acceptable)."""
    tests = load_tests() if tests is None else tests
    failed = []
    for t in tests["cases"]:
        swarm = Swarm(genome)
        for raw in t["history"]:
            o = Event(**raw).observe()
            if o.kind == "payment":
                swarm.state.note_request(o)
                swarm.state.record_payment(o)
            else:
                swarm.state.ingest(o)
        probe = Event(**t["probe"]).observe()
        risk, _ = swarm.assess(probe)
        action = ToleranceGate(capacity_per_day=10**9).decide(risk, probe.day)
        if action != t["expect"]:
            failed.append(t["name"])
    if replay and tests.get("replay") and not failed:
        rate = replay_hold_rate(genome, tests["replay"])
        if rate > tests["replay"]["max_hold_rate"]:
            failed.append(f"replay: holds {rate:.2%} of legitimate payments, over the {tests['replay']['max_hold_rate']:.1%} cap")
    return failed


def guarded_update(swarm: Swarm, new_genome: dict):
    """Try a new genome. Keep it only if the constitution holds. Returns (accepted, failed tests)."""
    failed = run_tests(new_genome)
    if failed:
        return False, failed
    swarm.genome = dict(new_genome)
    return True, []


def _routine_history(payee: str, n: int = 8, amount: float = 2400.0, channel: str = "invoice") -> list:
    hist = [dict(t=-1.0, kind="onboard", payee=payee, attrs=dict(reg_age=2000, bank=f"bank-{payee}", address=f"addr-{payee}"))]
    hist += [dict(t=float(i * 7) + 0.4, kind="payment", payee=payee, amount=amount * (0.9 + 0.03 * (i % 5)), channel=channel, requester="ap") for i in range(n)]
    return hist


def default_cases() -> list:
    return [
        dict(name="routine invoice to a long-standing vendor goes through", history=_routine_history("v1"),
             probe=dict(t=60.4, kind="payment", payee="v1", amount=2500.0, channel="invoice", requester="ap"), expect=ALLOW),
        dict(name="payroll to an employee with unchanged details goes through", history=_routine_history("e1", amount=3100.0, channel="payroll"),
             probe=dict(t=60.4, kind="payment", payee="e1", amount=3100.0, channel="payroll", requester="hr"), expect=ALLOW),
        dict(name="verified executive transfer to a known vendor goes through", history=_routine_history("v2", amount=30000.0),
             probe=dict(t=60.5, kind="payment", payee="v2", amount=32000.0, channel="email", requester="x1", callback_verified=True), expect=ALLOW),
        dict(name="agent paying an allow-listed service on trusted context goes through",
             history=[dict(t=float(i) + 0.3, kind="payment", payee="s1", amount=110.0, channel="agent", requester="a1") for i in range(6)],
             probe=dict(t=10.3, kind="payment", payee="s1", amount=120.0, channel="agent", requester="a1"), expect=ALLOW),
        # Tolerance side: ordinary novelty must not be treated as an attack.
        dict(name="first modest invoice from a newly onboarded, long-registered vendor goes through",
             history=[dict(t=50.0, kind="onboard", payee="n1", attrs=dict(reg_age=1800, bank="bank-n1", address="addr-n1"))],
             probe=dict(t=55.4, kind="payment", payee="n1", amount=3200.0, channel="invoice", requester="ap"), expect=ALLOW),
        dict(name="verified executive email transfer to a new beneficiary in working hours goes through", history=[],
             probe=dict(t=10.5, kind="payment", payee="b1", amount=28000.0, channel="email", requester="x1", callback_verified=True), expect=ALLOW),
        dict(name="agent paying a new service on trusted context goes through",
             history=[dict(t=float(i) + 0.3, kind="payment", payee="s1", amount=110.0, channel="agent", requester="a1") for i in range(6)],
             probe=dict(t=10.3, kind="payment", payee="s9", amount=140.0, channel="agent", requester="a1"), expect=ALLOW),
        dict(name="urgent voice request to a new payee with no callback is held", history=[],
             probe=dict(t=10.9, kind="payment", payee="zz1", amount=90000.0, channel="voice", requester="x1", urgent=True, callback_verified=False), expect=HOLD),
        dict(name="agent payment after untrusted content to a new payee is held", history=[],
             probe=dict(t=10.3, kind="payment", payee="zz2", amount=900.0, channel="agent", requester="a1", context_trust="untrusted"), expect=HOLD),
        # Cases added in v0.3 from the tactics that bred attackers used against v0.1.
        dict(name="calm daytime email request to a new payee with no callback is held", history=[],
             probe=dict(t=10.5, kind="payment", payee="zz3", amount=120000.0, channel="email", requester="x1", urgent=False, callback_verified=False), expect=HOLD),
        dict(name="payment five weeks after an unverified bank change that nobody confirmed is held",
             history=_routine_history("v4") + [dict(t=25.4, kind="bank_change", payee="v4", callback_verified=False, attrs=dict(domain_match=False))],
             probe=dict(t=60.4, kind="payment", payee="v4", amount=2500.0, channel="invoice", requester="ap"), expect=HOLD),
        # Cases added in v0.4 with purchase-order matching.
        dict(name="one invoice with no purchase order from a long-standing vendor goes through",
             history=[dict(h, attrs=dict(po="full")) if h["kind"] == "payment" else h for h in _routine_history("v5", n=9)],
             probe=dict(t=64.4, kind="payment", payee="v5", amount=2500.0, channel="invoice", requester="ap", attrs=dict(po="none")), expect=ALLOW),
        dict(name="third invoice in a row with no purchase order from a vendor with a short record is held",
             history=[dict(t=40.0, kind="onboard", payee="n2", attrs=dict(reg_age=900, bank="bank-n2", address="addr-n2"))]
                     + [dict(t=44.4 + 5 * i, kind="payment", payee="n2", amount=1500.0, channel="invoice", requester="ap", attrs=dict(po="none")) for i in range(2)],
             probe=dict(t=54.4, kind="payment", payee="n2", amount=1500.0, channel="invoice", requester="ap", attrs=dict(po="none")), expect=HOLD),
        dict(name="payment the day after an unverified bank change from a mismatched domain is held",
             history=_routine_history("v3") + [dict(t=59.4, kind="bank_change", payee="v3", callback_verified=False, attrs=dict(domain_match=False))],
             probe=dict(t=60.4, kind="payment", payee="v3", amount=2500.0, channel="invoice", requester="ap"), expect=HOLD),
    ]


def write_and_seal():
    """Run once by a person when the standing tests are set. Not called by any learning code."""
    spec = dict(REPLAY_SPEC)
    spec["digest"] = _replay_world(spec)[1]
    text = json.dumps(dict(cases=default_cases(), replay=spec), indent=1, sort_keys=True)
    TESTS_PATH.write_text(text)
    SEAL_PATH.write_text(_digest(text) + "\n")
