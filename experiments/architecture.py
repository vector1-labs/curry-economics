"""AI-transition scenarios and the public-stake mechanism (Result 55). Static, inside the model.

  python3 experiments/architecture.py POPULATION
"""
import copy, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import curry_ratio as cr

RES = os.path.join(HERE, "..", "results")
GOV = ("GFGD", "GFGN", "GFE", "GSLG", "GSLE")
DIVIDEND = 0.90


def shift(nodes, q):
    """A share q of pay under the cap becomes owner income in every non-government sector."""
    out = copy.deepcopy(nodes)
    for n in out:
        if n["id"] in GOV: continue
        H = n["H"]; under = H["W"] * H.get("ps", 1.0); moved = q * under
        W2 = H["W"] - moved
        H["ps"] = (under - moved) / W2 if W2 > 0 else 1.0
        H["W"] = W2; H["OI"] = max(H["OI"], 0) + moved
    return out


def ratio(nodes, p=cr.DEFAULT, stake=0.0):
    X = cr.arrays(nodes); C, IR, UR, CR = cr.score(X, p)
    if stake > 0:
        b = np.where(np.isnan(X["b"]), p["b"], X["b"])
        add = stake * ((DIVIDEND - b) * (X["OI"] - X["R"]) + (DIVIDEND - cr.EQ_SHARE) * p.get("g", 0.0) * X["G"])
        IR = np.minimum(1, IR + add / np.where(C > 0, C, 1)); CR = p["a"] * IR + (1 - p["a"]) * UR
    return float((C * CR).sum() / C.sum()), float((C * CR).sum()), float(C.sum()), float((C * IR).sum() / C.sum()), float((C * UR).sum() / C.sum())


def stake_to_hold(nodes, target, p=cr.DEFAULT):
    if ratio(nodes, p, 1.0)[0] < target: return None
    lo, hi = 0.0, 1.0
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if ratio(nodes, p, mid)[0] < target else (lo, mid)
    return hi


def main(pop):
    N = json.load(open(os.path.join(RES, "curry_inputs_sectors_2023.json")))["nodes"]
    base = ratio(N); closed = dict(cr.DEFAULT, oe=0.0)
    X = cr.arrays(N); pay_under = float((X["W"] * X["ps"]).sum()); gov_under = float(sum(n["H"]["W"] * n["H"].get("ps", 1.0) for n in N if n["id"] in GOV))
    out = dict(baseline=dict(ratio=round(base[0], 4), returned_per_person=round(base[1] * 1e9 / pop), income_return=round(base[3], 4), use_return=round(base[4], 4),
                             claim_bn=round(base[2], 1), pay_under_cap_bn=round(pay_under, 1), of_which_government_bn=round(gov_under, 1)),
               outcome_gaps_closed=dict(ratio=round(ratio(N, closed)[0], 4), returned_per_person=round(ratio(N, closed)[1] * 1e9 / pop)),
               stake_today={str(s): dict(ratio=round(ratio(N, stake=s)[0], 4), returned_per_person=round(ratio(N, stake=s)[1] * 1e9 / pop)) for s in (0.10, 0.25, 0.50, 1.0)},
               scenarios={})
    for q in (0.10, 0.25, 0.50):
        M = shift(N, q); r = ratio(M); s = stake_to_hold(M, base[0])
        out["scenarios"][str(q)] = dict(pay_moved_bn=round(q * (pay_under - gov_under), 1), ratio=round(r[0], 4), returned_per_person=round(r[1] * 1e9 / pop),
                                        lost_per_person=round((base[1] - r[1]) * 1e9 / pop), stake_to_hold_ratio=None if s is None else round(s, 3),
                                        ratio_at_full_stake=round(ratio(M, stake=1.0)[0], 4),
                                        with_gaps_closed=round(ratio(M, closed)[0], 4),
                                        stake_to_hold_with_gaps_closed=(lambda v: None if v is None else round(v, 3))(stake_to_hold(M, base[0], closed) if ratio(M, closed)[0] < base[0] else 0.0))
    json.dump(out, open(os.path.join(RES, "architecture_v0.59.json"), "w"), indent=1)
    return out


if __name__ == "__main__":
    print(json.dumps(main(float(sys.argv[1])), indent=1))
