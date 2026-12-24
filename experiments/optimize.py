"""Optimization on the sector graph (Result 49): embodied return, and two levers solved exactly.

Static, inside the model, no behavioural response. Rule in BRIEF.md, fixed before computing.
  python3 experiments/optimize.py BEA_FOLDER POPULATION
"""
import json, os, sys
import numpy as np
from scipy.optimize import linprog

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import curry_ratio as cr

RES = os.path.join(HERE, "..", "results")
DIVIDEND_SHARE, MAX_RATE, SHIFT = 0.90, 0.50, 0.10


def tables(bea, year=2023):
    import pyreadr
    rd = lambda name: list(pyreadr.read_r(os.path.join(bea, name + ".rda")).values())[0]
    use = rd(f"Summary_Use_{year}_PRO_AfterRedef_17sch").fillna(0.0)
    names = rd("Summary_IndustryCodeName_2017"); names = dict(zip(names.iloc[:, 0], names.iloc[:, 1]))
    va = list(rd("Summary_ValueAddedCodeName_2017").iloc[:, 0])
    inds = [c for c in use.columns if c in use.index and c in names]
    z = use.loc[inds, inds].to_numpy(float) / 1e3
    x = z.sum(0) + sum(use.loc[r, inds].to_numpy(float) for r in va) / 1e3
    return inds, z, x, x - z.sum(1)                                  # billions; final demand net of imports


def setup(bea, p=cr.DEFAULT):
    inds, z, x, f = tables(bea)
    N = {n["id"]: n for n in json.load(open(os.path.join(RES, "curry_inputs_sectors_2023.json")))["nodes"]}
    nodes = [N[c] for c in inds]; X = cr.arrays(nodes); C, IR, UR, CR = cr.score(X, p)
    Linv = np.linalg.inv(np.eye(len(inds)) - z / np.where(x > 0, x, 1.0))
    c_out, r_out = C / x, C * CR / x                                # claim and value returned per dollar of output
    return dict(inds=inds, nodes=nodes, X=X, C=C, CR=CR, x=x, f=f, L=Linv, claim_emb=c_out @ Linv, ret_emb=r_out @ Linv, p=p)


def lever_a(S, budget):
    """Levy on owner income net of reinvestment plus owners' gain, paid as an equal dividend. Linear program."""
    X, p = S["X"], S["p"]; b = np.where(np.isnan(X["b"]), p["b"], X["b"])
    base_oi = X["OI"] - X["R"]; base_g = p.get("g", 0.0) * X["G"]
    gain = np.concatenate([p["a"] * (DIVIDEND_SHARE - b), np.full(len(b), p["a"] * (DIVIDEND_SHARE - cr.EQ_SHARE))])  # value returned per dollar levied
    ub = MAX_RATE * np.concatenate([base_oi, base_g])
    res = linprog(-gain, A_ub=[np.ones(2 * len(b))], b_ub=[budget], bounds=list(zip(np.zeros(2 * len(b)), ub)), method="highs")
    lev = res.x; return float(gain @ lev), lev[:len(b)] + lev[len(b):], float(lev.sum())


def lever_b(S):
    """Move final demand by at most SHIFT per sector, total unchanged. Linear program."""
    f = S["f"]; ok = f > 0
    lo = np.where(ok, (1 - SHIFT) * f, f); hi = np.where(ok, (1 + SHIFT) * f, f)
    res = linprog(-S["ret_emb"], A_eq=[np.ones(len(f))], b_eq=[f.sum()], bounds=list(zip(lo, hi)), method="highs")
    return float(S["ret_emb"] @ (res.x - f)), res.x - f, float(S["claim_emb"] @ (res.x - f))


def main(bea, pop):
    out = {}
    for label, p in (("with_owners_gain", cr.DEFAULT), ("without_owners_gain", dict(cr.DEFAULT, g=0.0))):
        S = setup(bea, p); C, CR = S["C"], S["CR"]; V = float((C * CR).sum()); nm = lambda i: S["nodes"][i].get("short", S["nodes"][i]["name"])
        emb = sorted(({"sector": nm(i), "claim_per_dollar": round(float(S["claim_emb"][i]), 3), "returned_per_dollar": round(float(S["ret_emb"][i]), 3),
                       "embodied_ratio": round(float(S["ret_emb"][i] / S["claim_emb"][i]), 3), "own_ratio": round(float(CR[i]), 3), "final_demand_bn": round(float(S["f"][i]), 1)}
                      for i in range(len(C)) if S["f"][i] > 20), key=lambda r: r["embodied_ratio"])
        o = dict(claim_bn=round(float(C.sum()), 1), value_returned_bn=round(V, 1), ratio=round(V / float(C.sum()), 4), value_returned_per_person=round(V * 1e9 / pop),
                 check_supply_chain=round(float(S["ret_emb"] @ S["f"]) / V, 4), embodied_lowest=emb[:10], embodied_highest=emb[-10:][::-1], levy={}, )
        for B in (250.0, 500.0, 1000.0, 1e9):
            g, lev, raised = lever_a(S, B); top = np.argsort(-lev)[:8]
            o["levy"]["ceiling" if B > 1e8 else str(int(B))] = dict(raised_bn=round(raised, 1), gain_bn=round(g, 1), gain_per_person=round(g * 1e9 / pop), ratio=round((V + g) / float(C.sum()), 4),
                                                                   sectors=[(nm(i), round(float(lev[i]), 1)) for i in top if lev[i] > 0.05])
        gb, df, dclaim = lever_b(S); up = np.argsort(-df)[:8]; dn = np.argsort(df)[:8]
        o["demand_shift"] = dict(gain_bn=round(gb, 1), gain_per_person=round(gb * 1e9 / pop), change_in_claim_bn=round(dclaim, 1), ratio=round((V + gb) / (float(C.sum()) + dclaim), 4),
                                 moved_bn=round(float(np.abs(df).sum() / 2), 1), more=[(nm(i), round(float(df[i]), 1)) for i in up if df[i] > 0.05], less=[(nm(i), round(float(df[i]), 1)) for i in dn if df[i] < -0.05])
        g5 = o["levy"]["500"]["gain_bn"]
        o["both_500_and_shift"] = dict(gain_bn=round(g5 + gb, 1), gain_per_person=round((g5 + gb) * 1e9 / pop), ratio=round((V + g5 + gb) / (float(C.sum()) + dclaim), 4))
        out[label] = o
    json.dump(out, open(os.path.join(RES, "optimize_v0.51.json"), "w"), indent=1)
    return out


if __name__ == "__main__":
    o = main(sys.argv[1], float(sys.argv[2])); print(json.dumps(o["with_owners_gain"], indent=1)[:3000])
