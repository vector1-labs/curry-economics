"""Who gains and who loses in the AI transition, with and without the public stake (Result 57).

  python3 experiments/who_gains.py POPULATION
"""
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import curry_ratio as cr
import transition as tr
from architecture import GOV, DIVIDEND

RES = os.path.join(HERE, "..", "results")
WORKERS = 154.5e6      # workers in the BLS wage survey (Result 37)


def main(pop, q=0.25):
    J = json.load(open(os.path.join(RES, "curry_inputs_sectors_2023.json"))); N = J["nodes"]; X = cr.arrays(N); p = cr.DEFAULT
    gov = np.array([n["id"] in GOV for n in N]); under = X["W"] * X["ps"]
    pay_per_worker = float(under.sum()) * 1e9 / WORKERS
    spend_pp = J["pub"]["hh"] * 1e9 / pop
    moved = float(np.where(gov, 0.0, q * under).sum())
    displaced = moved * 1e9 / pay_per_worker
    base_ratio = tr.run(N, 0.0, 0.3, 0.5, 0.5, 0.8)["ratio"]
    out = dict(share=q, pay_per_worker=round(pay_per_worker), household_spending_per_person=round(spend_pp), displaced_workers_m=round(displaced / 1e6, 1), cases={})
    for name, k in tr.CASES.items():
        r = tr.run(N, q, **k)
        s = tr.solve(lambda v: tr.run(N, q, stake=v, **k)["ratio"], base_ratio)
        owner_base = float((X["OI"] + (1 - k["phi"]) * (1 - k["c"]) * np.where(gov, 0.0, q * under) - X["R"] + p["g"] * X["G"]).sum())   # owner income after reinvestment and owners' gain; the AI providers' own owners are left out of the base
        price_gain = r["price_fall"] * spend_pp
        def div(st): return st * owner_base * 1e9 / pop
        loss_a, loss_b = pay_per_worker, (1 - k["omega"]) * pay_per_worker
        groups = {"displaced, no new work": (displaced * (1 - k["rho"]), -loss_a), "displaced, new work": (displaced * k["rho"], -loss_b),
                  "worker not displaced": (WORKERS - displaced, 0.0), "not in work": (pop - WORKERS, 0.0)}
        whole = (loss_a - price_gain) / (owner_base * 1e9 / pop)
        out["cases"][name] = dict(parameters=k, price_gain_per_person=round(price_gain), stake_that_holds_ratio=round(s, 3), dividend_per_person_at_that_stake=round(div(s)),
                                  dividend_per_person_at_full_stake=round(div(1.0)), stake_that_makes_displaced_whole=round(whole, 2),
                                  groups={g: dict(people_m=round(n / 1e6, 1), change_no_stake=round(d + price_gain), change_with_stake=round(d + price_gain + div(s))) for g, (n, d) in groups.items()})
    json.dump(out, open(os.path.join(RES, "who_gains_v0.61.json"), "w"), indent=1)
    return out


if __name__ == "__main__":
    print(json.dumps(main(float(sys.argv[1])), indent=1))
