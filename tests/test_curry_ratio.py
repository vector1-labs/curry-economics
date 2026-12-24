import json, os, sys
import pytest
np = pytest.importorskip("numpy")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "experiments"))
import curry_ratio as cr

ROOT = os.path.join(os.path.dirname(__file__), "..", "results")


def load(fn):
    return json.load(open(os.path.join(ROOT, fn)))["nodes"]


def test_ratio_is_between_zero_and_one_and_totals_hold():
    N = load("curry_inputs_sectors_2023.json")
    for n in N: n["A"]["z"] = n["A"].get("z0", n["A"]["z"]); n["A"]["h"] = n["A"].get("h0", n["A"]["h"])   # the judged values, before evidence replaced some of them
    C, IR, UR, CR = cr.score(cr.arrays(N), dict(cr.DEFAULT, g=0.0, hn=0.0))
    assert len(N) == 71 and np.all((CR >= 0) & (CR <= 1)) and np.all((IR >= 0) & (IR <= 1))
    assert abs(C.sum() / 1e3 - 23.46) < 0.05 and abs((cr.score(cr.arrays(N), dict(cr.DEFAULT, oe=0.0, g=0.0, hn=0.0))[0] * (1 - cr.score(cr.arrays(N), dict(cr.DEFAULT, oe=0.0, g=0.0, hn=0.0))[3])).sum() / 1e3 - 6.90) < 0.05


def test_counting_all_pay_and_all_owner_income_returns_everything_on_income():
    N = load("curry_inputs_sectors_2023.json"); X = cr.arrays(N); X["b"] = np.full(len(N), np.nan)
    p = dict(cr.DEFAULT, b=1.0, pt=1.0, g=0.0)
    assert np.allclose(cr.score(X, p)[1], 1.0)


def test_robustness_is_repeatable_and_bounded():
    N = load("curry_inputs_sectors_2023.json")
    a = cr.robustness(N, draws=50, seed=1); b = cr.robustness(N, draws=50, seed=1)
    assert all(np.allclose(x, y) for x, y in zip(a, b))
    assert np.all(a[0] <= a[2]) and abs(a[3].sum() - 10) < 1e-9


def test_levy_raises_the_ratio_and_zero_levy_changes_nothing():
    N = load("curry_inputs_sectors_2023.json")
    C, CR, CR0, levy0 = cr.with_levy(N, 0.0)
    assert np.allclose(CR, CR0) and levy0.sum() == 0
    C, CR, CR2, levy = cr.with_levy(N, 0.25)
    assert levy.sum() > 0 and np.all(CR2 >= CR - 1e-12) and cr.system_ratio(C, CR2) > cr.system_ratio(C, CR)


def test_owners_gain_raises_the_claim_and_lowers_the_ratio_where_gain_is_positive():
    N = load("curry_inputs_sectors_2023.json"); X = cr.arrays(N)
    C0, _, _, CR0 = cr.score(X, dict(cr.DEFAULT, g=0.0)); C1, IR1, _, CR1 = cr.score(X, dict(cr.DEFAULT, g=1.0))
    pos = X["G"] > 0
    assert pos.sum() > 20 and np.all(C1[pos] > C0[pos]) and np.all(CR1[pos] <= CR0[pos] + 1e-12)
    assert np.all(C1 >= 0.5 * C0 - 1e-9) and np.all((IR1 >= 0) & (IR1 <= 1))


def test_losses_in_market_value_do_not_count():
    N = load("curry_inputs_sectors_2023.json"); X = cr.arrays(N)
    raw = np.array([n["H"].get("G", 0.0) for n in N]); neg = raw < 0
    C0, _, _, CR0 = cr.score(X, dict(cr.DEFAULT, g=0.0)); C1, _, _, CR1 = cr.score(X)
    assert neg.sum() > 5 and np.all(X["G"] >= 0) and np.allclose(C1[neg], C0[neg]) and np.allclose(CR1[neg], CR0[neg])


def test_inputs_rebuilt_from_raw_tables_match_the_file_in_use():
    a = {n["id"]: n for n in load("curry_inputs_sectors_2023.json")}; b = load("curry_inputs_sectors_2023_rebuilt.json")
    assert len(b) == 71 and set(a) == {n["id"] for n in b}
    for n in b:
        for k in ("W", "T", "OI", "R"):
            assert abs(n["H"][k] - a[n["id"]]["H"][k]) <= 0.1, (n["id"], k)
        assert abs(n["H"]["ps"] - a[n["id"]]["H"]["ps"]) < 1e-9 and n["A"] == a[n["id"]]["A"]


def test_harm_cancels_less_of_an_essential_output():
    N = load("curry_inputs_sectors_2023.json"); X = cr.arrays(N)
    _, _, UR0, _ = cr.score(X, dict(cr.DEFAULT, hn=0.0)); _, _, UR1, _ = cr.score(X, dict(cr.DEFAULT, hn=1.0))
    assert np.all(UR1 >= UR0 - 1e-12) and (UR1 > UR0 + 1e-6).sum() > 20
    i = [n["id"] for n in N].index("111CA"); assert UR1[i] > 2 * UR0[i]
