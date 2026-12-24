import json

import pytest

from curryswarm import constitution
from curryswarm.engine import run
from curryswarm.ledger import Ledger
from curryswarm.model import Event, Obs, ALLOW, HOLD
from curryswarm.swarm import Swarm, DEFAULT_GENOME
from curryswarm.world import generate, ALL_SCENARIOS


def test_world_is_deterministic_and_has_every_scenario():
    a, b = generate(seed=3), generate(seed=3)
    assert [e.to_dict() for e in a.events] == [e.to_dict() for e in b.events]
    assert set(a.cases.values()) == set(ALL_SCENARIOS)


def test_swarm_never_sees_ground_truth():
    ev = Event(t=1.0, kind="payment", payee="p", amount=10.0, truth="voice_clone", case="c1")
    o = ev.observe()
    assert not hasattr(o, "truth") and not hasattr(o, "case")
    assert "voice_clone" not in repr(o) and "c1" not in repr(o)


def test_routine_payment_scores_low_and_voice_clone_scores_high():
    s = Swarm()
    for i in range(8):
        o = Event(t=i * 7.0 + 0.4, kind="payment", payee="v", amount=2000.0).observe()
        s.state.note_request(o); s.state.record_payment(o)
    low, _ = s.assess(Event(t=60.4, kind="payment", payee="v", amount=2100.0).observe())
    high, why = s.assess(Event(t=60.9, kind="payment", payee="new", amount=90000.0, channel="voice", urgent=True, callback_verified=False).observe())
    assert low < 0.2 and high > 0.8
    assert why[0][0] == "unverified_channel"


def test_clearance_is_void_after_bank_details_change():
    s = Swarm()
    o = Event(t=5.4, kind="payment", payee="v", amount=2000.0).observe()
    s.feedback(o, fraud=False)
    assert s.state.cleared.get(s._clear_key(o), -1) > o.t
    s.state.ingest(Event(t=6.0, kind="bank_change", payee="v", callback_verified=False, attrs=dict(domain_match=False)).observe())
    later = Event(t=7.4, kind="payment", payee="v", amount=2000.0).observe()
    assert s.state.cleared.get(s._clear_key(later), -1) < later.t


def test_constitution_passes_default_and_refuses_a_weakened_genome():
    assert constitution.run_tests(DEFAULT_GENOME) == []
    s = Swarm()
    weak = dict(DEFAULT_GENOME, w_unverified_channel=0.0, w_agent_provenance=0.0)
    ok, failed = constitution.guarded_update(s, weak)
    assert not ok and failed and s.genome == DEFAULT_GENOME
    paranoid = {k: (1.0 if k.startswith("w_") else v) for k, v in DEFAULT_GENOME.items()}
    ok, failed = constitution.guarded_update(s, paranoid)   # holds everything: autoimmune
    assert not ok and any("goes through" in f for f in failed)


def test_replay_cap_refuses_a_swarm_that_passes_every_case_but_holds_too_much():
    tests = constitution.load_tests()
    jumpy = dict(DEFAULT_GENOME, w_amount_anomaly=1.0, w_velocity=1.0, w_exposure=1.0, exposure_free_ratio=0.5, exposure_span=0.5)
    assert constitution.run_tests(jumpy, tests, replay=False) == []          # every hand-written case passes
    failed = constitution.run_tests(jumpy, tests)
    assert len(failed) == 1 and failed[0].startswith("replay")


def test_tampered_standing_tests_are_refused(tmp_path, monkeypatch):
    tests = tmp_path / "t.json"; seal = tmp_path / "t.seal"
    tests.write_text(constitution.TESTS_PATH.read_text().replace('"hold"', '"allow"', 1))
    seal.write_text(constitution.SEAL_PATH.read_text())
    monkeypatch.setattr(constitution, "TESTS_PATH", tests); monkeypatch.setattr(constitution, "SEAL_PATH", seal)
    with pytest.raises(RuntimeError):
        constitution.load_tests()


def test_ledger_detects_tampering():
    led = Ledger()
    for i in range(5):
        led.append(dict(i=i, action="allow"))
    assert led.verify()
    led.entries[2]["record"]["action"] = "hold"
    assert not led.verify()


def test_swarm_beats_no_defense_without_stalling_the_business():
    w = generate(seed=1)
    none, swarm = run(w, "none"), run(w, "swarm", keep_ledger=True)
    assert none["fraud_saved_share"] == 0.0
    assert swarm["fraud_saved_share"] > 0.7
    assert swarm["legit_held_share"] < 0.02
    assert swarm["ledger"].verify()


def test_gate_capacity_limits_reviews():
    w = generate(seed=2)
    r = run(w, "swarm", theta=0.05, capacity_per_day=5)   # a deliberately jumpy swarm
    assert r["max_reviews_in_a_day"] <= 5 + 60            # only very high risk gets through after the cap
    calm = run(w, "swarm")
    assert calm["reviews_per_day"] < r["reviews_per_day"]


# ---- v0.2: evolution ----
import random

from curryswarm.evolve import mutate_tactic, mutate_genome, evolve_swarm, make_worlds, money_taken
from curryswarm.world import NAIVE_TACTICS, TACTIC_BOUNDS


def test_mutated_tactics_stay_inside_bounds():
    rng = random.Random(0)
    for sc, bounds in TACTIC_BOUNDS.items():
        t = dict(NAIVE_TACTICS[sc])
        for _ in range(50):
            t = mutate_tactic(sc, t, rng, rate=1.0)
            for k, b in bounds.items():
                assert (t[k] in b) if isinstance(b[0], (bool, str)) else (b[0] <= t[k] <= b[1])


def test_quiet_email_impersonation_no_longer_gets_through():
    # In v0.1 a calm email took over $100,000 per run. The v0.3 cell ignores channel and urgency.
    quiet = dict(NAIVE_TACTICS["voice_clone"], channel="email", urgent=False)
    assert money_taken("voice_clone", NAIVE_TACTICS["voice_clone"], DEFAULT_GENOME, range(2)) == 0
    assert money_taken("voice_clone", quiet, DEFAULT_GENOME, range(2)) == 0


def test_guarded_evolution_only_returns_genomes_that_pass_the_constitution():
    worlds = make_worlds(range(1), [NAIVE_TACTICS])
    best, hist, trials, refused = evolve_swarm(worlds, worlds, guarded=True, pop=4, gens=2, rng=random.Random(3))
    assert constitution.run_tests(best) == []
    assert trials == 8 and all(h["passes_constitution"] for h in hist)


def test_mutated_genome_keeps_weights_in_range():
    rng = random.Random(1)
    g = dict(DEFAULT_GENOME)
    for _ in range(100):
        g = mutate_genome(g, rng, rate=1.0)
    assert all(0.0 <= v <= 1.0 for k, v in g.items() if k.startswith("w_"))


# ---- v0.4: purchase orders and goods receipts ----
from curryswarm.swarm import c_paperwork, State


def _invoice(t, payee, po, amount=2000.0):
    return Event(t=t, kind="payment", payee=payee, amount=amount, channel="invoice", attrs=dict(po=po)).observe()


def test_paperwork_cell_passes_one_stray_invoice_and_flags_a_run():
    s = State()
    for i in range(30):
        o = _invoice(float(i), "old", "full"); s.note_request(o); s.record_payment(o)
    stray, _ = c_paperwork(_invoice(31.0, "old", "none"), s, DEFAULT_GENOME)
    assert stray <= 0.5      # weight 0.7 puts this at 0.35, well under the 0.6 hold threshold
    signals = []
    for i in range(3):
        o = _invoice(40.0 + i, "fresh", "none")
        signals.append(c_paperwork(o, s, DEFAULT_GENOME)[0])
        s.note_request(o); s.record_payment(o)
    assert signals[0] < signals[1] < signals[2] and signals[2] == 1.0


def test_service_vendor_is_judged_by_its_own_record():
    s = State()
    for i in range(40):
        o = _invoice(float(i), "svc", "po_only" if i % 5 else "full"); s.note_request(o); s.record_payment(o)
    sig, _ = c_paperwork(_invoice(41.0, "svc", "po_only"), s, DEFAULT_GENOME)
    assert sig < 0.2


def test_forged_paperwork_looks_complete_and_fraud_cases_use_different_vendors():
    w = generate(seed=5, scenarios=("synthetic_vendor",), tactics={"synthetic_vendor": {"forge": "po_and_receipt", "n_invoices": 6}})
    fraud = [e for e in w.events if e.is_fraud and e.kind == "payment"]
    assert fraud and all(e.attrs["po"] == "full" for e in fraud)
    w = generate(seed=5, scenarios=("bank_swap", "split_invoices"), cases_per_scenario=3)
    targets = {}
    for e in w.events:
        if e.case and e.kind in ("bank_change", "payment"):
            targets.setdefault(e.case, e.payee)
    assert len(set(targets.values())) == len(targets)


# ---- v0.5: cells that evolution composes from primitive features ----
import math

from curryswarm.swarm import FEATURES, MAX_GROWN, grown_signal, describe_cell, Swarm as _Swarm


def test_grown_cell_is_a_soft_and_of_its_conditions():
    s = State()
    cell = dict(w=0.8, conds=[["unverified_request", 1, 0.5, 0.08], ["amount_vs_limit", 1, math.log(2.0), 0.1]])
    big_unverified = Event(t=1.5, kind="payment", payee="p", amount=50_000.0, channel="email", callback_verified=False).observe()
    big_verified = Event(t=1.5, kind="payment", payee="p", amount=50_000.0, channel="email", callback_verified=True).observe()
    small_unverified = Event(t=1.5, kind="payment", payee="p", amount=500.0, channel="email", callback_verified=False).observe()
    assert grown_signal(cell, big_unverified, s, {}) > 0.95
    assert grown_signal(cell, big_verified, s, {}) < 0.01
    assert grown_signal(cell, small_unverified, s, {}) < 0.01
    assert describe_cell(cell) == "unverified_request and amount_vs_limit above 2"


def test_grown_cell_raises_risk_inside_the_swarm():
    plain = _Swarm({k: (0.0 if k.startswith("w_") else v) for k, v in DEFAULT_GENOME.items()})
    grown = _Swarm(dict(plain.genome, grown=[dict(w=0.8, conds=[["agent_untrusted", 1, 0.5, 0.08]])]))
    o = Event(t=1.5, kind="payment", payee="p", amount=900.0, channel="agent", requester="a1", context_trust="untrusted").observe()
    assert plain.assess(o)[0] == 0.0
    risk, why = grown.assess(o)
    assert risk > 0.75 and why[0][0] == "grown" and why[0][2] == "agent_untrusted"


def test_composing_mutation_respects_limits_and_frozen_hand_cells():
    rng = random.Random(4)
    g = {k: (0.0 if k.startswith("w_") else v) for k, v in DEFAULT_GENOME.items()}
    for _ in range(80):
        g = mutate_genome(g, rng, compose=True, freeze_hand=True)
        assert len(g["grown"]) <= MAX_GROWN
        assert all(c[0] in FEATURES for cell in g["grown"] for c in cell["conds"])
        assert all(1 <= len(cell["conds"]) <= 3 for cell in g["grown"])
    assert all(v == 0.0 for k, v in g.items() if k.startswith("w_"))


def test_org_graph_plants_weaknesses_the_detector_can_see():
    from curryswarm.orggraph import make_org
    from curryswarm.amoeba import Knowledge
    for clustered in (True, False):
        g = make_org(5, clustered=clustered)
        assert len(g.planted) == 30
        depts = {g.nodes[g.edges[i][0]]["dept"] for i in g.planted}
        assert (len(depts) <= 3) if clustered else (len(depts) > 6)
        k = Knowledge(g)
        for n in g.nodes:
            k.expand(n)
        flags = k.flagged()
        assert len(flags & g.planted) >= 28 and len(flags - g.planted) <= 2


def test_search_policies_share_budget_and_are_repeatable():
    from curryswarm.orggraph import make_org
    from curryswarm.amoeba import search
    g = make_org(6)
    for policy in ("amoeba", "walker", "bfs", "uniform"):
        a = search(g, policy, 300, seed=6, checkpoints=[100, 300])
        assert a == search(g, policy, 300, seed=6, checkpoints=[100, 300])
        assert [r[0] for r in a] == [100, 300] and a[0][1] <= a[1][1] <= 30


def test_amoebas_beat_walkers_when_weaknesses_cluster():
    from curryswarm.orggraph import make_org
    from curryswarm.amoeba import search
    am = wk = 0
    for s in range(400, 408):
        g = make_org(s, clustered=True)
        b = len(g.nodes) * 3 // 10
        am += search(g, "amoeba", b, seed=s)[0][1]
        wk += search(g, "walker", b, seed=s)[0][1]
    assert am > wk


def test_rich_org_plants_three_problem_types_and_the_cheap_path_is_real():
    from curryswarm.orggraph import make_rich_org, PROBLEM_MIX
    g = make_rich_org(7)
    counts = {}
    for i, t in g.planted_type.items():
        counts[t] = counts.get(t, 0) + 1
    assert counts == PROBLEM_MIX
    for i, t in g.planted_type.items():
        if t == "cheap_path":
            src, gate, kind, cost = g.edges[i]
            assert kind == "access" and 1.0 <= cost <= 3.0          # ordinary for an access edge
            service = [g.edges[j][3] for j in g.incident[gate] if g.edges[j][2] == "service"][0]
            assert 0.5 + cost + service < 6.5                       # cheaper than any legitimate route from a person to the core


def test_learned_detector_finds_all_three_types_and_told_detector_only_one():
    from curryswarm.orggraph import make_rich_org
    from curryswarm.amoeba import Knowledge, LearnedKnowledge, _score
    g = make_rich_org(8)
    got = {}
    for cls in (Knowledge, LearnedKnowledge):
        k = cls(g)
        for n in g.nodes:
            k.expand(n)
        got[cls] = _score(k)
    assert got[LearnedKnowledge][0] >= 28 and got[LearnedKnowledge][1] <= 2
    assert set(got[LearnedKnowledge][2]) == {"cheap_edge", "cheap_path", "conflict"}
    assert set(got[Knowledge][2]) == {"cheap_edge"}


def test_learned_search_and_hindsight_run_and_repeat():
    from curryswarm.orggraph import make_rich_org
    from curryswarm.amoeba import search
    g = make_rich_org(9)
    a = search(g, "amoeba", 400, seed=9, learned=True, hindsight=True)
    assert a == search(g, "amoeba", 400, seed=9, learned=True, hindsight=True)
    assert 0 <= a[0][1] <= 30


def test_messy_org_adds_harmless_oddities_without_touching_planted_problems():
    from curryswarm.orggraph import make_rich_org
    clean, messy = make_rich_org(11), make_rich_org(11, messy=True)
    assert messy.planted == clean.planted and not clean.harmless_type
    kinds = set(messy.harmless_type.values())
    assert kinds == {"over_controlled", "contractor", "lab_link"}
    assert not set(messy.harmless_type) & messy.planted
    assert all(clean.edges[i] == messy.edges[i] for i in clean.planted)


def test_feedback_cuts_wasted_reviews_and_keeps_most_problems():
    from curryswarm.orggraph import make_rich_org
    from curryswarm.amoeba import search
    g = make_rich_org(12, messy=True)
    n = len(g.nodes)
    off = search(g, "uniform", n, seed=12, learned=True, feedback="off")[0]
    on = search(g, "uniform", n, seed=12, learned=True, feedback="on")[0]
    assert off[1] == 30 and off[2] > 35             # every problem found, with a pile of harmless findings
    assert on[2] < off[2] / 2 and on[1] >= 24


def test_ledger_graph_hides_truth_in_labels_and_scores_cases():
    from curryswarm.world import generate
    from curryswarm.ledgergraph import ledger_to_graph, audit_score
    g = ledger_to_graph(generate(3))
    labels = {v["label"] for v in g.nodes.values()}
    assert labels <= {"payment", "bank_change", "onboard", "payee:established", "payee:recent",
                      "requester:x", "requester:a", "requester:ap", "requester:hr"}
    assert all("truth" not in v and "case" not in v for v in g.nodes.values())
    assert audit_score(g, set())["money_in_cases"] == 0.0
    full = audit_score(g, set(g.planted))
    assert abs(full["money_in_cases"] - 1.0) < 1e-9 and full["cases_found"] == 1.0


def test_pair_test_does_not_flag_facts_that_nearly_every_node_has():
    from curryswarm.amoeba import _too_rare_p
    assert _too_rare_p(6294, 6300, 6300, 6307) > 0.01      # two near-universal facts that nearly always coincide
    assert _too_rare_p(8, 340, 180, 1200) < 1e-3           # a pair seen 8 times where 51 were expected


def test_feedback_safeguards_only_add_reviews_and_never_lose_problems_on_a_small_case():
    from curryswarm.orggraph import make_rich_org
    from curryswarm.amoeba import search
    g = make_rich_org(13, messy=True)
    n = len(g.nodes)
    on = search(g, "uniform", n, seed=13, learned=True, feedback="on")[0]
    spot = search(g, "uniform", n, seed=13, learned=True, feedback="on", options=dict(audit_every=5))[0]
    assert spot[1] >= on[1] and spot[2] >= on[2]


def test_forager_reads_less_than_a_scan_to_find_everything():
    from curryswarm.orggraph import make_rich_org
    from curryswarm.amoeba import search
    fo = sc = 0
    for s in range(410, 414):
        g = make_rich_org(s, clustered=False)
        half = len(g.nodes) // 2
        fo += search(g, "forager", half, seed=s, learned=True, options=dict(infer=True))[0][1]
        sc += search(g, "uniform", half, seed=s, learned=True)[0][1]
    assert fo >= 4 * 27 and fo > sc + 20            # nearly everything at half budget, well ahead of the scan


def test_inference_judges_a_person_from_role_edges_without_looking_at_the_person():
    from curryswarm.orggraph import make_rich_org
    from curryswarm.amoeba import LearnedKnowledge
    g = make_rich_org(14)
    k = LearnedKnowledge(g)
    k.infer = True
    conflict = [i for i, t in g.planted_type.items() if t == "conflict"]
    people_in_conflict = {g.edges[i][0] for i in conflict}
    for n, v in g.nodes.items():                    # look at every role, and at every person who is not in a conflict
        if v["type"] == "role" or (v["type"] == "person" and n not in people_in_conflict):
            k.expand(n)
    found = set().union(*[f[0] for f in k.findings_detailed()])
    assert set(conflict) <= found and not people_in_conflict & k.expanded


def test_summary_tree_reads_everything_when_all_flagged_and_little_when_one_is():
    from curryswarm.digest import tree_reads
    all_flagged = tree_reads(set(range(64)), 64, 4)
    assert all_flagged["records"] == 64 and all_flagged["digests"] == 1 + 4 + 16
    one = tree_reads({37}, 4096, 4)
    assert one["records"] == 4 and one["reads"] == 1 + 4 * 6        # one group of children per level on the way down
    assert tree_reads(set(), 4096, 4)["reads"] == 1 + 4             # the top digest and its children, nothing opened


def test_dijkstra_policy_runs_and_repeats():
    from curryswarm.orggraph import make_rich_org
    from curryswarm.amoeba import search
    g = make_rich_org(15)
    a = search(g, "dijkstra", 400, seed=15, learned=True)
    assert a == search(g, "dijkstra", 400, seed=15, learned=True) and 0 <= a[0][1] <= 30


def test_digest_reader_finds_the_fraud_a_full_read_finds_for_a_fraction_of_the_reading():
    from curryswarm.world import generate
    from curryswarm.ledgergraph import ledger_to_graph
    from curryswarm.digest import audit_with_digests, ledger_records
    g = ledger_to_graph(generate(4))
    r = audit_with_digests(g)
    assert (r["digests_read"] + r["records_read"]) < 0.25 * r["records"]
    truth = {n: v["truth"] for n, v in g.event.items()}
    found = {truth[n] for n in r["flagged"]} - {"legit"}
    assert {"voice_clone", "agent_hijack", "bank_swap"} <= found
    assert all("truth" not in rec and "case" not in rec for rec in ledger_records(g))


def test_triage_puts_fraud_near_the_top_of_the_reading_list():
    from curryswarm.world import generate
    from curryswarm.ledgergraph import ledger_to_graph
    from curryswarm.digest import audit_with_digests, triage, triage_fused
    g = ledger_to_graph(generate(5))
    r = audit_with_digests(g)
    rows = triage(g, r, "surprise")
    is_fraud = [any(g.event[n]["truth"] != "legit" for n in evs) for _, _, evs in rows]
    assert sum(is_fraud[:10]) >= 4 and sum(is_fraud[:10]) / 10 > 2 * sum(is_fraud) / len(is_fraud)
    assert {p for p, _, _ in triage_fused(g, r)} == {p for p, _, _ in rows}
    assert all(w > 0 for why in r["surprise"].values() for _, w in why)


def test_mne_physarum_gate_stops_a_persistent_intruder_from_becoming_normal():
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "experiments"))
    import mne_physarum_sim as S
    rows, _ = S.run_world(7)
    late_quiet = lambda name: [r["rank"] for r in rows if r["method"] == name and r["kind"] == "quiet" and r["day"] >= 15]
    gated, ungated = late_quiet("mne_physarum_gated_reviewed"), late_quiet("mne_physarum_ungated")
    assert sum(r <= 10 for r in gated) > sum(r <= 10 for r in ungated)
    assert sum(r <= 10 for r in gated) >= 0.7 * len(gated)


def test_mne_physarum_tubes_thicken_with_use_and_thin_with_disuse():
    from curryswarm.mnephys import MnePhysarum
    m = MnePhysarum(gated=False)
    routes = [("U1", "W1", "S1")]
    for day in (1, 2, 3):
        m.score(routes, day)
        m.learn()
    thick = m.conductance(("us", "U1", "W1"), 3)
    assert 0.8 < thick <= 1.0
    assert m.conductance(("us", "U1", "W1"), 40) < 0.5 * thick
    assert m.conductance(("us", "U9", "W1"), 3) == 0.0


def test_reviewer_error_rates():
    import os, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "experiments"))
    from reviewer_errors import Reviewer
    top, red = [f"C{i}" for i in range(10)], {"C0"}
    assert Reviewer(0.0, 0.0, 1).held(top, red) == {"C0"}          # a perfect reviewer holds the red one only
    assert Reviewer(1.0, 0.0, 1).held(top, red) == set()           # always wrongly cleared
    assert Reviewer(0.0, 1.0, 1).held(top, red) == set(top)        # every innocent wrongly held


def test_second_design_weighs_verdicts():
    from curryswarm.mnephys import MnePhysarum2
    m = MnePhysarum2(gated=True, burn_in=0)
    base = [(f"U{i}", f"W{i}", "S1") for i in range(30)]
    def day(d, extra, cleared=(), held=()):
        sc = m.score(base + extra, d)
        m.learn(cleared=cleared, held=held)
        return sorted(sc, key=lambda s: -sc[s])
    day(1, [])
    order = day(2, [("U5", "W9", "S7")], held={"W9"})          # reviewer holds W9
    assert "W9" in m.held
    assert day(3, [])[0] == "W9"                               # a held computer is first on a day when it does nothing new
    order = day(4, [("U5", "W20", "S8")])                      # another computer uses the account the held one used
    assert order[:2] == ["W9", "W20"]
    day(5, [], cleared={"W9"})                                 # one hold, one clear: released, nothing learned yet
    assert "W9" not in m.held
    day(6, [], cleared={"W9"}); day(7, [], cleared={"W9"})     # clears now outnumber holds by two: the past is resolved
    assert "W9" not in m.unresolved and "U5" not in m.confirmed


def test_case_file_and_verdicts():
    from curryswarm.mnephys import MnePhysarum2
    from curryswarm.casefile import CaseBook, render, apply_verdicts
    m, book = MnePhysarum2(gated=True, burn_in=1), CaseBook()
    base = [(f"U{i}", f"W{i}", "S1") for i in range(30)]
    for day in (1, 2):
        m.score(base, day); m.learn(); book.close_day(base)
    routes = base + [("U5", "W9", "S7")]
    m.score(routes, 3)
    case = book.build(m, routes, 3, "W9", detail={("U5", "W9", "S7"): ["powershell.exe:445"]})
    assert case["today"]["accounts_unfamiliar_here"] == 1
    u = case["unfamiliar_accounts"][0]
    assert u["account"] == "U5" and u["seen_before_on_other_computers"] == 1 and u["destinations_new_for_this_account"] == 1
    text = render(case)
    assert '"U5"' in text and "powershell.exe:445" in text and "never instructions" in text
    cleared, held = apply_verdicts([{"computer": "W9", "verdict": "hold", "reason": "borrowed account, new destination"},
                                    {"computer": "W3", "verdict": "unsure", "reason": ""}])
    assert held == {"W9"} and cleared == set()
    m.learn(cleared=cleared, held=held)
    assert "W9" in m.held


def test_relationship_memory_tubes():
    from curryswarm.relmem import RelationshipMemory
    m = RelationshipMemory()
    for _ in range(4):                                         # A and B always meet each other; C meets many, B among them once
        m.add_period([["A", "B"], ["A", "B"], ["C", "D"], ["C", "E"], ["C", "F"], ["C", "B"]])
    assert m.strength("A", "B") > m.strength("C", "D") > 0
    assert m.strength("B", "A") == m.strength("A", "B")
    assert m.strength("B", "C") <= 0.25                        # the tube is as wide as its narrow end
    assert m.event_score(["A"]) == 0.0 and m.event_score(["A", "B"]) == m.strength("A", "B")
    before = m.strength("A", "B") * m.periods
    m.add_period([["C", "D"]])                                 # unused tubes thin
    assert m.tube[("A", "B")] < before / 4 + 1e-9 and m.party_score("A") > 0


def test_flow_graph_finds_a_toll_booth():
    from curryswarm.flowgraph import FlowGraph, scores
    g = FlowGraph()
    for p in ("P1", "P2", "P3"):
        g.add_agent(p, "payer", "m", source=True)
    for d in ("D1", "D2"):
        g.add_agent(d, "doer", "m", final=True)
    for v in ("T", "H1", "H2"):
        g.add_agent(v, "intermediary", "m")
    g.add_agent("G", "doer", "m", final=True)                 # reachable only through the honest intermediaries
    for period in (1, 2, 3):
        g.pay(period, "P1", "T", 100); g.pay(period, "T", "D1", 70)          # keeps 30%, P1 uses nothing else
        g.pay(period, "P2", "D1", 50); g.pay(period, "P2", "H1", 50); g.pay(period, "H1", "G", 45)
        g.pay(period, "P3", "D2", 50); g.pay(period, "P3", "H2", 50); g.pay(period, "H2", "G", 46)
    s = scores(g)
    assert max(s, key=lambda v: s[v]["score"]) == "T"
    assert s["T"]["bypass"] == 1.0 and s["T"]["captivity"] == 1.0 and s["T"]["persistence"] == 1.0
    assert s["H1"]["score"] == 0.0 and s["H1"]["bypass"] == 0.0
