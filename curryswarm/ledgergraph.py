"""Adapter: draw the payment world as a graph the amoebas can crawl. No fraud rules are given.

Every event (a payment, a bank change, an onboarding) becomes a node. It is tied to the payee it
concerns and to whoever asked for it. A payment's edge carries the amount (as a logarithm, since
amounts span four orders of magnitude) and is named for the rail it used. Everything else the
ledger records about an event is attached to its node as plain facts: was it urgent, was a callback
done, did it carry a purchase order, was it in office hours.

Ground truth (which events were fraud) is kept for scoring only. Payee ids are not used as labels,
because the simulator's ids for fraudulent payees are recognisable.
"""
from __future__ import annotations

import math

from .orggraph import OrgGraph


def ledger_to_graph(world) -> OrgGraph:
    events = world.events
    g = OrgGraph()
    g.planted_type, g.harmless_type = {}, {}
    g.stake = {}                         # edge -> money at stake (the payment's amount)
    g.event = {}                         # event node -> dict(truth, case, amount, kind)
    first_seen = {}
    for e in events:
        first_seen.setdefault(e.payee, e.t)
    for payee, t in first_seen.items():
        g.add_node("payee:" + payee, "payee", payee)
        g.nodes["payee:" + payee]["label"] = "payee:established" if t < 0 else "payee:recent"
    for n, e in enumerate(events):
        nid = f"ev{n}"
        g.add_node(nid, "event", e.payee)
        g.nodes[nid]["label"] = e.kind
        facts = [f"urgent:{e.urgent}", f"callback:{e.callback_verified}", f"context:{e.context_trust}",
                 "hours:" + ("office" if 7 <= (e.t - math.floor(e.t)) * 24 <= 19 else "out")]
        if e.kind != "payment":
            facts.append("channel:" + e.channel)
        for key, val in sorted(e.attrs.items()):
            if isinstance(val, (bool, str)) and key not in ("bank", "address"):
                facts.append(f"{key}:{val}")
        g.nodes[nid]["facts"] = facts
        fraud = e.truth != "legit"
        if e.kind == "payment":
            i = g.add_edge("payee:" + e.payee, nid, "paid_by:" + e.channel, math.log10(max(e.amount, 1.0)), planted=fraud)
        else:
            i = g.add_edge("payee:" + e.payee, nid, "about", 1.0, planted=fraud)
        if fraud:
            g.planted_type[i] = e.truth
        g.stake[i] = e.amount if e.kind == "payment" else 0.0
        if e.requester:
            rid = "req:" + e.requester
            if rid not in g.nodes:
                g.add_node(rid, "requester", "requesters")
                g.nodes[rid]["label"] = "requester:" + e.requester.rstrip("0123456789")
            j = g.add_edge(nid, rid, "asked_by", 1.0, planted=fraud)
            g.stake[j] = g.stake[i]
            if fraud:
                g.planted_type[j] = e.truth
        g.event[nid] = dict(truth=e.truth, case=e.case, amount=e.amount if e.kind == "payment" else 0.0, kind=e.kind, t=e.t)
    return g


def audit_score(g: OrgGraph, hits: set) -> dict:
    """What a set of confirmed planted edges amounts to in money and in cases.

    money_flagged    share of fraud money in payments the swarm itself raised
    money_in_cases   share of fraud money in cases where the reviewer confirmed at least one event,
                     on the assumption that a confirmed event leads to the whole case being examined
    """
    hit_events = set()
    for i in hits:
        s, d, _, _ = g.edges[i]
        hit_events.add(s if s in g.event else d)
    total = sum(v["amount"] for v in g.event.values() if v["truth"] != "legit")
    cases = {v["case"] for v in g.event.values() if v["truth"] != "legit"}
    found_cases = {g.event[n]["case"] for n in hit_events}
    by_scn, tot_scn = {}, {}
    for c in cases:
        scn = c.rsplit("-", 1)[0]
        tot_scn[scn] = tot_scn.get(scn, 0) + 1
        by_scn[scn] = by_scn.get(scn, 0) + (c in found_cases)
    return {"money_flagged": sum(g.event[n]["amount"] for n in hit_events) / total,
            "money_in_cases": sum(v["amount"] for v in g.event.values() if v["case"] in found_cases) / total,
            "cases_found": len(found_cases) / len(cases),
            "cases_by_scenario": {s: by_scn[s] / tot_scn[s] for s in sorted(tot_scn)}}
