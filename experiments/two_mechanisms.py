"""Transition income for displaced workers plus a universal dividend (Result 58).

  python3 experiments/two_mechanisms.py POPULATION
"""
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import curry_ratio as cr
import transition as tr
from architecture import GOV
from who_gains import WORKERS

RES = os.path.join(HERE, "..", "results")


def one(N, J, pop, q, k, rate, base_ratio):
    X = cr.arrays(N); p = cr.DEFAULT; gov = np.array([n["id"] in GOV for n in N]); under = X["W"] * X["ps"]
    pay = float(under.sum()) * 1e9 / WORKERS; moved_v = np.where(gov, 0.0, q * under); moved = float(moved_v.sum())
    displaced = moved * 1e9 / pay
    base = float((X["OI"] + (1 - k["phi"]) * (1 - k["c"]) * moved_v - X["R"] + p["g"] * X["G"]).sum())   # $bn the stake draws on
    lost = moved * (1 - k["rho"] * k["omega"])                                                            # pay lost by displaced workers, $bn
    s_t = rate * lost / base
    r_t = tr.run(N, q, stake_t=s_t, **k)["ratio"]
    s_u = 0.0 if r_t >= base_ratio else tr.solve(lambda v: tr.run(N, q, stake=v, stake_t=s_t, **k)["ratio"], base_ratio)
    r = tr.run(N, q, stake=s_u or 0.0, stake_t=s_t, **k)
    price_gain = r["price_fall"] * J["pub"]["hh"] * 1e9 / pop; div = (s_u or 0.0) * base * 1e9 / pop
    la, lb = pay, (1 - k["omega"]) * pay
    grp = lambda loss: round(-loss * (1 - rate) + price_gain + div)
    return dict(transition_stake=round(s_t, 3), dividend_stake=None if s_u is None else round(s_u, 3), total_stake=None if s_u is None else round(s_t + s_u, 3),
                transition_income_bn=round(rate * lost, 1), dividend_per_person=round(div), ratio=round(r["ratio"], 4), ratio_with_transition_income_only=round(r_t, 4),
                displaced_m=round(displaced / 1e6, 1), change={"displaced, no new work": grp(la), "displaced, new work": grp(lb), "everyone else": round(price_gain + div)})


def main(pop):
    J = json.load(open(os.path.join(RES, "curry_inputs_sectors_2023.json"))); N = J["nodes"]
    base_ratio = tr.run(N, 0.0, 0.3, 0.5, 0.5, 0.8)["ratio"]
    out = {}
    for name, qs in (("central", (0.10, 0.25, 0.50)), ("harsh", (0.25,)), ("kind", (0.25,))):
        out[name] = {str(q): {str(rate): one(N, J, pop, q, tr.CASES[name], rate, base_ratio) for rate in (0.5, 0.7, 1.0)} for q in qs}
    json.dump(out, open(os.path.join(RES, "two_mechanisms_v0.62.json"), "w"), indent=1)
    return out


if __name__ == "__main__":
    print(json.dumps(main(float(sys.argv[1])), indent=1))
