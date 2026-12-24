"""The swarm: a population of small cells, each watching one pattern in the flow.

A cell returns a signal in [0, 1] and a plain-words reason. The swarm combines the
weighted signals, then raises the result for entities near a recent confirmed problem
("inflammation") and lowers it for flows a person has just cleared ("tolerance").

The genome is a flat dict of numbers. Later, evolution changes genomes and nothing else.
"""
from __future__ import annotations

import math
from collections import defaultdict
from copy import deepcopy

from .model import Obs, APPROVAL_THRESHOLD

DEFAULT_GENOME = {
    # cell weights
    "w_new_payee": 0.35, "w_unverified_channel": 0.75, "w_bank_change": 0.90, "w_structuring": 0.35,
    "w_velocity": 0.45, "w_shared_attribute": 0.60, "w_young_vendor": 0.30, "w_agent_provenance": 0.85,
    "w_out_of_hours": 0.20, "w_amount_anomaly": 0.35, "w_exposure": 0.70, "w_probation": 0.60, "w_paperwork": 0.70,
    # cell parameters
    "bank_change_tau_days": 14.0, "structuring_floor": 0.85, "structuring_window_days": 7.0,
    "velocity_window_days": 3.0, "young_vendor_days": 60.0,
    "exposure_window_days": 7.0, "exposure_free_ratio": 2.0, "exposure_span": 4.0,
    "probation_budget": 5000.0, "probation_step": 2500.0, "probation_payments": 6.0,
    "paperwork_window_days": 21.0, "paperwork_slack": 2.0,
    # swarm dynamics
    "inflammation_beta": 0.5, "alert_decay_per_day": 0.85, "tolerance_factor": 0.6, "tolerance_days": 30.0,
}


PAPERWORK_GAP = {"full": 0.0, "po_only": 0.5, "none": 1.0}


class State:
    """What the swarm remembers. Built only from observations."""

    def __init__(self):
        self.paid = defaultdict(list)          # payee -> [(t, amount)] payments that went through
        self.requests = defaultdict(list)      # payee -> [(t, amount)] every payment request seen
        self.agent_paid = defaultdict(set)     # agent -> payees it has paid
        self.bank_change = {}                  # payee -> (t, verified, domain_match)
        self.profile = {}                      # payee -> dict(reg_age, bank, address, t)
        self.by_bank = defaultdict(set)
        self.by_address = defaultdict(set)
        self.channel_stats = defaultdict(lambda: [0, 0.0, 0.0])   # channel -> n, mean, M2 of log amount
        self.alert = {}                        # entity -> (level, t)
        self.cleared = {}                      # (payee, channel, bank details) -> t_until
        self.paperwork = defaultdict(list)     # payee -> [(t, gap)] for invoices: 0 complete, 0.5 no receipt, 1 no order
        self.paperwork_all = [0, 0.0]          # company-wide count and total gap, for the base rate
        self.company_log = []                  # (t, amount) for every invoice request, in time order
        self.company_ptr = 0
        self.company_sum = 0.0
        self.vouched = set()                   # payees a person has reviewed and released
        self.bank_ok = set()                   # payees whose latest bank change a person has confirmed

    def ingest(self, o: Obs):
        if o.kind == "onboard":
            bank, address = o.attr("bank"), o.attr("address")
            self.profile[o.payee] = dict(reg_age=o.attr("reg_age", 9999), bank=bank, address=address, t=o.t)
            if bank:
                self.by_bank[bank].add(o.payee)
            if address:
                self.by_address[address].add(o.payee)
        elif o.kind == "bank_change":
            self.bank_change[o.payee] = (o.t, o.callback_verified, bool(o.attr("domain_match", True)))
            self.bank_ok.discard(o.payee)

    def note_request(self, o: Obs):
        self.requests[o.payee].append((o.t, o.amount))
        if o.channel == "invoice":
            gap = PAPERWORK_GAP.get(o.attr("po", "full"), 0.0)
            self.paperwork[o.payee].append((o.t, gap))
            self.paperwork_all[0] += 1
            self.paperwork_all[1] += gap
            self.company_log.append((o.t, o.amount))
            self.company_sum += o.amount

    def record_payment(self, o: Obs):
        self.paid[o.payee].append((o.t, o.amount))
        if o.channel == "agent":
            self.agent_paid[o.requester].add(o.payee)
        s = self.channel_stats[o.channel]
        x = math.log(max(o.amount, 1.0))
        s[0] += 1
        d = x - s[1]
        s[1] += d / s[0]
        s[2] += d * (x - s[1])

    def company_invoices_30d(self, t: float) -> float:
        log = self.company_log
        while self.company_ptr < len(log) and log[self.company_ptr][0] < t - 30.0:
            self.company_sum -= log[self.company_ptr][1]
            self.company_ptr += 1
        return max(self.company_sum, 1.0)

    def neighbours(self, payee: str) -> set:
        p = self.profile.get(payee)
        if not p:
            return set()
        out = set()
        if p["bank"]:
            out |= self.by_bank[p["bank"]]
        if p["address"]:
            out |= self.by_address[p["address"]]
        out.discard(payee)
        return out

    def alert_level(self, entity: str, t: float, decay: float) -> float:
        if entity not in self.alert:
            return 0.0
        level, t0 = self.alert[entity]
        return level * (decay ** max(0.0, t - t0))


# ---- cells: each returns (signal in [0, 1], reason) ----

def c_new_payee(o, s, g):
    if o.channel == "agent":
        return (1.0, "agent has never paid this payee") if o.payee not in s.agent_paid[o.requester] else (0.0, "")
    n = len(s.paid[o.payee])
    return (1.0 / (1 + n), "payee has little or no payment history") if n < 3 else (0.0, "")


def c_unverified_channel(o, s, g):
    # A transfer request that skipped the callback check. Channel and urgency do not matter:
    # what matters is that nobody confirmed it, and whether the money goes somewhere new.
    if o.channel not in ("voice", "video", "email") or o.callback_verified:
        return 0.0, ""
    new = len(s.paid[o.payee]) < 3
    return (1.0 if new else 0.5), f"{o.channel} request with no callback check" + (" to a payee with little history" if new else "")


def c_bank_change(o, s, g):
    bc = s.bank_change.get(o.payee)
    if not bc:
        return 0.0, ""
    t, verified, domain_match = bc
    age = o.t - t
    if age < 0:
        return 0.0, ""
    if verified or o.payee in s.bank_ok:
        return 0.15 * math.exp(-age / g["bank_change_tau_days"]), f"bank details changed {age:.0f} days ago, verified"
    # Unverified: the signal does not fade with time. It stays until a person confirms the change.
    return (0.7 if domain_match else 1.0), f"bank details changed {age:.0f} days ago and nobody has confirmed the change"


def c_structuring(o, s, g):
    lo = g["structuring_floor"] * APPROVAL_THRESHOLD
    if not (lo <= o.amount < APPROVAL_THRESHOLD):
        return 0.0, ""
    prior = sum(1 for t, a in s.requests[o.payee] if o.t - t <= g["structuring_window_days"] and lo <= a < APPROVAL_THRESHOLD)
    return min(1.0, 0.3 + 0.35 * prior), f"amount just under the approval limit, {prior} similar in the last week"


def c_velocity(o, s, g):
    win = g["velocity_window_days"]
    recent = sum(1 for t, _ in s.requests[o.payee] if o.t - t <= win)
    hist = s.paid[o.payee]
    span = max(o.t - hist[0][0], 14.0) if hist else 14.0
    expected = len(hist) / span * win
    excess = recent - expected
    if excess <= 1.0:
        return 0.0, ""
    return 1.0 - math.exp(-(excess - 1.0) / 1.5), f"{recent} requests to this payee in {win:.0f} days, about {expected:.1f} expected"


def c_shared_attribute(o, s, g):
    if o.payee in s.vouched:      # a person has already looked at this link and released the payment
        return 0.0, ""
    nb = s.neighbours(o.payee)
    return (1.0, "payee shares a bank account or address with another party") if nb else (0.0, "")


def c_young_vendor(o, s, g):
    p = s.profile.get(o.payee)
    if not p:
        return 0.0, ""
    age = p["reg_age"] + (o.t - p["t"])
    lim = g["young_vendor_days"]
    return (1.0 - age / lim, f"vendor registered {age:.0f} days ago") if age < lim else (0.0, "")


def c_agent_provenance(o, s, g):
    if o.channel != "agent":
        return 0.0, ""
    return (1.0, "agent acted after reading untrusted content") if o.context_trust == "untrusted" else (0.0, "")


def c_out_of_hours(o, s, g):
    if o.channel in ("agent", "payroll", "invoice"):
        return 0.0, ""
    return (1.0, "request made outside working hours") if (o.hour < 6 or o.hour >= 20) else (0.0, "")


def c_amount_anomaly(o, s, g):
    hist = s.paid[o.payee]
    x = math.log(max(o.amount, 1.0))
    if len(hist) >= 5:
        xs = [math.log(max(a, 1.0)) for _, a in hist]
        m = sum(xs) / len(xs)
        sd = max(0.2, (sum((v - m) ** 2 for v in xs) / (len(xs) - 1)) ** 0.5)
    else:
        n, m, m2 = s.channel_stats[o.channel]
        if n < 30:
            return 0.0, ""
        sd = max(0.2, (m2 / (n - 1)) ** 0.5)
    z = (x - m) / sd
    return (min(1.0, (z - 1.5) / 2.0), f"amount is unusually large for this flow (z={z:.1f})") if z > 1.5 else (0.0, "")


def c_exposure(o, s, g):
    # Total requested for this payee in the window, against what this payee normally receives.
    # There is no fixed amount to step under: splitting at any size adds up.
    if o.channel != "invoice":
        return 0.0, ""
    hist = s.paid[o.payee]
    if len(hist) < 3:
        return 0.0, ""
    win = g["exposure_window_days"]
    cum = o.amount + sum(a for t, a in s.requests[o.payee] if o.t - t <= win)
    span = max(o.t - hist[0][0], 14.0)
    typical_window = sum(a for _, a in hist) / span * win
    amounts = sorted(a for _, a in hist)
    median = amounts[len(amounts) // 2]
    baseline = max(typical_window, 1.5 * median)
    ratio = cum / baseline
    free = g["exposure_free_ratio"]
    if ratio <= free:
        return 0.0, ""
    return min(1.0, (ratio - free) / g["exposure_span"]), f"${cum:,.0f} requested for this payee in {win:.0f} days, {ratio:.1f} times its usual"


def c_probation(o, s, g):
    # A payee with a short record gets a spending budget that grows with each clean payment.
    if o.channel != "invoice" or o.payee in s.vouched:
        return 0.0, ""
    hist = s.paid[o.payee]
    if len(hist) >= g["probation_payments"]:
        return 0.0, ""
    budget = g["probation_budget"] + g["probation_step"] * len(hist)
    cum = o.amount + sum(a for _, a in hist)
    if cum <= budget:
        return 0.0, ""
    return min(1.0, cum / budget - 1.0), f"${cum:,.0f} to a payee with {len(hist)} past payments, over its ${budget:,.0f} starting budget"


def c_paperwork(o, s, g):
    # Three-way match. A real purchase leaves an order and a goods receipt. This cell adds up the
    # missing paperwork on a payee's recent invoices and compares it with what is normal: the
    # payee's own long-run rate if it has one (service vendors rarely have receipts), otherwise
    # the company-wide rate. It asks whether the payee has more missing paperwork than expected,
    # so one stray invoice passes and a run of them does not.
    if o.channel != "invoice":
        return 0.0, ""
    gap_now = PAPERWORK_GAP.get(o.attr("po", "full"), 0.0)
    if gap_now == 0.0:
        return 0.0, ""
    win = g["paperwork_window_days"]
    rows = s.paperwork[o.payee]
    recent = [gp for t, gp in rows if o.t - t <= win]
    older = [gp for t, gp in rows if o.t - t > win]
    n_all, total_all = s.paperwork_all
    if o.payee in s.vouched and rows:
        base = sum(gp for _, gp in rows) / len(rows)     # a person has looked: judge it by its own record
    elif len(older) >= 8:
        base = sum(older) / len(older)
    else:
        base = (total_all / n_all) if n_all >= 200 else 0.07
    n = len(recent) + 1
    observed = sum(recent) + gap_now
    expected = n * base
    excess = observed - expected
    scale = max(g["paperwork_slack"], 3.0 * math.sqrt(max(expected, 0.0)))
    if excess <= 0:
        return 0.0, ""
    what = "no purchase order" if gap_now == 1.0 else "no goods receipt"
    return min(1.0, excess / scale), f"{what}; this payee's recent invoices are missing more paperwork than usual ({observed:.1f} against {expected:.1f} expected)"


CELLS = {
    "new_payee": c_new_payee, "unverified_channel": c_unverified_channel, "bank_change": c_bank_change,
    "structuring": c_structuring, "velocity": c_velocity, "shared_attribute": c_shared_attribute,
    "young_vendor": c_young_vendor, "agent_provenance": c_agent_provenance, "out_of_hours": c_out_of_hours,
    "amount_anomaly": c_amount_anomaly, "exposure": c_exposure, "probation": c_probation,
    "paperwork": c_paperwork,
}


# ---- primitive features: the raw material evolution can build new cells from ----

def _median(xs):
    xs = sorted(xs)
    return xs[len(xs) // 2]


def f_n_paid(o, s): return float(len(s.paid[o.payee]))
def f_days_known(o, s): return (o.t - s.paid[o.payee][0][0]) if s.paid[o.payee] else 0.0
def f_amount_vs_limit(o, s): return o.amount / APPROVAL_THRESHOLD
def f_requests_3d(o, s): return 1.0 + sum(1 for t, _ in s.requests[o.payee] if o.t - t <= 3.0)
def f_cum_paid(o, s): return o.amount + sum(a for _, a in s.paid[o.payee])
def f_unverified_request(o, s): return 1.0 if (o.channel in ("voice", "video", "email") and not o.callback_verified) else 0.0
def f_agent_untrusted(o, s): return 1.0 if (o.channel == "agent" and o.context_trust == "untrusted") else 0.0
def f_agent_new_payee(o, s): return 1.0 if (o.channel == "agent" and o.payee not in s.agent_paid[o.requester]) else 0.0
def f_shared_links(o, s): return float(len(s.neighbours(o.payee)))
def f_out_of_hours(o, s): return 1.0 if (o.hour < 6 or o.hour >= 20) else 0.0
def f_is_invoice(o, s): return 1.0 if o.channel == "invoice" else 0.0
def f_is_transfer_request(o, s): return 1.0 if o.channel in ("voice", "video", "email") else 0.0
def f_vouched(o, s): return 1.0 if o.payee in s.vouched else 0.0
def f_paperwork_now(o, s): return PAPERWORK_GAP.get(o.attr("po", "full"), 0.0) if o.channel == "invoice" else 0.0


def f_amount_vs_median(o, s):
    hist = s.paid[o.payee]
    if len(hist) >= 3:
        return o.amount / max(_median([a for _, a in hist]), 1.0)
    n, m, _ = s.channel_stats[o.channel]
    return o.amount / math.exp(m) if n >= 30 else 1.0


def f_week_ratio(o, s):
    hist = s.paid[o.payee]
    if len(hist) < 3:
        return 0.0
    cum = o.amount + sum(a for t, a in s.requests[o.payee] if o.t - t <= 7.0)
    span = max(o.t - hist[0][0], 14.0)
    return cum / max(sum(a for _, a in hist) / span * 7.0, 1.5 * _median([a for _, a in hist]))


def f_bank_pending(o, s):
    bc = s.bank_change.get(o.payee)
    return 1.0 if (bc and not bc[1] and o.payee not in s.bank_ok and o.t >= bc[0]) else 0.0


def f_bank_change_age(o, s):
    bc = s.bank_change.get(o.payee)
    return (o.t - bc[0]) if (bc and o.t >= bc[0]) else 999.0


def f_reg_age(o, s):
    p = s.profile.get(o.payee)
    return (p["reg_age"] + (o.t - p["t"])) if p else 9999.0


def f_paperwork_run(o, s):
    if o.channel != "invoice":
        return 0.0
    return PAPERWORK_GAP.get(o.attr("po", "full"), 0.0) + sum(gp for t, gp in s.paperwork[o.payee] if o.t - t <= 21.0)


def f_paperwork_share(o, s):
    if o.channel != "invoice":
        return 0.0
    recent = [gp for t, gp in s.paperwork[o.payee] if o.t - t <= 21.0]
    return (PAPERWORK_GAP.get(o.attr("po", "full"), 0.0) + sum(recent)) / (len(recent) + 1)


def f_spend_share(o, s):
    if o.channel != "invoice":
        return 0.0
    mine = o.amount + sum(a for t, a in s.requests[o.payee] if o.t - t <= 30.0)
    return mine / (s.company_invoices_30d(o.t) + o.amount)


# name -> (function, low, high, compare in log space). Low and high bound the thresholds evolution may pick.
FEATURES = {
    "n_paid": (f_n_paid, 0.0, 20.0, False), "days_known": (f_days_known, 0.0, 120.0, False),
    "amount_vs_median": (f_amount_vs_median, 0.5, 10.0, True), "amount_vs_limit": (f_amount_vs_limit, 0.1, 3.0, True),
    "week_ratio": (f_week_ratio, 0.5, 10.0, True), "requests_3d": (f_requests_3d, 1.0, 10.0, False),
    "cum_paid": (f_cum_paid, 1000.0, 200000.0, True), "bank_pending": (f_bank_pending, 0.0, 1.0, False),
    "bank_change_age": (f_bank_change_age, 0.0, 60.0, False), "unverified_request": (f_unverified_request, 0.0, 1.0, False),
    "agent_untrusted": (f_agent_untrusted, 0.0, 1.0, False), "agent_new_payee": (f_agent_new_payee, 0.0, 1.0, False),
    "shared_links": (f_shared_links, 0.0, 2.0, False), "reg_age": (f_reg_age, 10.0, 720.0, True),
    "out_of_hours": (f_out_of_hours, 0.0, 1.0, False), "is_invoice": (f_is_invoice, 0.0, 1.0, False),
    "is_transfer_request": (f_is_transfer_request, 0.0, 1.0, False), "vouched": (f_vouched, 0.0, 1.0, False),
    "paperwork_now": (f_paperwork_now, 0.0, 1.0, False), "paperwork_run": (f_paperwork_run, 0.0, 5.0, False),
    "paperwork_share": (f_paperwork_share, 0.0, 1.0, False), "spend_share": (f_spend_share, 0.005, 0.5, True),
}
BINARY_FEATURES = {k for k, v in FEATURES.items() if (v[1], v[2]) == (0.0, 1.0) and k not in ("paperwork_now", "paperwork_share")}
MAX_GROWN = 8


def grown_signal(cell: dict, o, s, cache: dict) -> float:
    """A grown cell is a short AND of soft conditions on primitive features."""
    sig = 1.0
    for name, op, thr, soft in cell["conds"]:
        if name not in cache:
            fn, lo, hi, logspace = FEATURES[name]
            x = fn(o, s)
            cache[name] = math.log(max(x, 1e-9)) if logspace else x
        z = op * (cache[name] - thr) / max(soft, 1e-6)
        sig *= 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z))))
        if sig < 1e-3:
            return 0.0
    return sig


def describe_cell(cell: dict) -> str:
    parts = []
    for name, op, thr, soft in cell["conds"]:
        value = math.exp(thr) if FEATURES[name][3] else thr
        if name in BINARY_FEATURES:
            parts.append(name if op > 0 else f"not {name}")
        else:
            parts.append(f"{name} {'above' if op > 0 else 'below'} {value:,.3g}")
    return " and ".join(parts)


class Swarm:
    def __init__(self, genome: dict | None = None, inflammation: bool = True, tolerance: bool = True):
        self.genome = dict(DEFAULT_GENOME if genome is None else genome)
        self.state = State()
        self.inflammation = inflammation
        self.tolerance = tolerance

    def clone_with(self, genome: dict) -> "Swarm":
        other = Swarm(genome, self.inflammation, self.tolerance)
        other.state = deepcopy(self.state)
        return other

    def assess(self, o: Obs):
        """Return (risk in [0, 1], reasons sorted by contribution)."""
        g, s = self.genome, self.state
        keep, contributions = 1.0, []
        for name, fn in CELLS.items():
            sig, why = fn(o, s, g)
            c = max(0.0, min(1.0, g[f"w_{name}"] * sig))
            if c > 0:
                keep *= 1.0 - c
                contributions.append((c, name, why))
        grown = g.get("grown")
        if grown:
            cache = {}
            for cell in grown:
                c = max(0.0, min(1.0, cell["w"] * grown_signal(cell, o, s, cache)))
                if c > 0.005:
                    keep *= 1.0 - c
                    contributions.append((c, "grown", describe_cell(cell)))
        risk = 1.0 - keep
        if self.inflammation:
            a = max(s.alert_level(o.payee, o.t, g["alert_decay_per_day"]),
                    0.5 * s.alert_level(o.requester, o.t, g["alert_decay_per_day"]))
            if a > 0.01:
                risk = 1.0 - (1.0 - risk) * (1.0 - g["inflammation_beta"] * a)
                contributions.append((g["inflammation_beta"] * a, "inflammation", "near a recently confirmed problem"))
        if self.tolerance and s.cleared.get(self._clear_key(o), -1) > o.t:
            risk *= g["tolerance_factor"]
        contributions.sort(reverse=True)
        return risk, [(n, round(c, 3), w) for c, n, w in contributions]

    def feedback(self, o: Obs, fraud: bool):
        """A person reviewed a held payment. Learn from the verdict."""
        s, g = self.state, self.genome
        if fraud:
            s.bank_change.pop(o.payee, None)     # the reviewer restores the payee's real bank details
            s.alert[o.payee] = (1.0, o.t)
            for nb in s.neighbours(o.payee):
                s.alert[nb] = (0.7, o.t)
            if o.requester and o.channel == "agent":
                s.alert[o.requester] = (0.7, o.t)
        else:
            s.cleared[self._clear_key(o)] = o.t + g["tolerance_days"]
            s.vouched.add(o.payee)
            if o.payee in s.bank_change:
                s.bank_ok.add(o.payee)

    def _clear_key(self, o: Obs):
        # A clearance covers one payee, one channel and one set of bank details.
        # If the bank details change afterwards, the clearance no longer applies.
        return (o.payee, o.channel, self.state.bank_change.get(o.payee, (None,))[0])
