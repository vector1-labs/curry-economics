"""A twenty-year path for the AI transition with time-limited transition income (Result 59).

  python3 experiments/time_path.py POPULATION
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
YEARS, Q_END, C, PHI, OMEGA, RATE = 20, 0.50, 0.3, 0.5, 0.8, 0.70


def path(N, J, pop, h, D):
    X = cr.arrays(N); p = cr.DEFAULT; gov = np.array([n["id"] in GOV for n in N]); under = X["W"] * X["ps"]
    pay = float(under.sum()) * 1e9 / WORKERS
    pool = float(np.where(gov, 0.0, under).sum()) * 1e9 / pay                 # workers whose ordinary pay can be taken over
    base_ratio = tr.run(N, 0.0, C, PHI, 0.5, OMEGA)["ratio"]
    cohort = pool * Q_END / YEARS                                             # newly displaced each year
    rows = {}
    for t in range(1, YEARS + 1):
        q = Q_END * t / YEARS
        ages = np.arange(t)                                                   # years since displacement, newest cohort first
        still = cohort * (1 - h) ** ages                                      # still without work, by cohort
        back = cohort - still
        covered = ages < D if D is not None else np.ones(t, bool)
        U, Rw = float(still.sum()), float(back.sum())
        cost = RATE * pay * (float(still[covered].sum()) + (1 - OMEGA) * float(back[covered].sum())) / 1e9   # $bn
        rho = Rw / (U + Rw)
        moved_v = np.where(gov, 0.0, q * under)
        base = float((X["OI"] + (1 - PHI) * (1 - C) * moved_v - X["R"] + p["g"] * X["G"]).sum())
        s_t = cost / base
        k = dict(c=C, phi=PHI, rho=rho, omega=OMEGA)
        r_t = tr.run(N, q, stake_t=s_t, **k)["ratio"]
        s_u = 0.0 if r_t >= base_ratio else tr.solve(lambda v: tr.run(N, q, stake=v, stake_t=s_t, **k)["ratio"], base_ratio)
        if t in (5, 10, 15, 20):
            rows[str(t)] = dict(share_taken_over=round(q, 3), displaced_so_far_m=round((U + Rw) / 1e6, 1), without_work_m=round(U / 1e6, 1),
                                without_work_and_unsupported_m=round(float(still[~covered].sum()) / 1e6, 1), transition_income_bn=round(cost),
                                transition_stake=round(s_t, 3), dividend_stake=None if s_u is None else round(s_u, 3),
                                total_stake=None if s_u is None else round(s_t + s_u, 3), dividend_per_person=None if s_u is None else round(s_u * base * 1e9 / pop))
    return rows


def main(pop):
    J = json.load(open(os.path.join(RES, "curry_inputs_sectors_2023.json"))); N = J["nodes"]
    out = {"h=0.25, support 2 years": path(N, J, pop, 0.25, 2), "h=0.25, support 5 years": path(N, J, pop, 0.25, 5),
           "h=0.25, support without limit": path(N, J, pop, 0.25, None), "h=0.15, support without limit": path(N, J, pop, 0.15, None)}
    json.dump(out, open(os.path.join(RES, "time_path_v0.63.json"), "w"), indent=1)
    return out


if __name__ == "__main__":
    print(json.dumps(main(float(sys.argv[1])), indent=1))
