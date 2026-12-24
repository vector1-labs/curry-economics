"""AI transition with responses: prices, AI cost, re-employment (Result 56). Comparative statics, inside the model.

  python3 experiments/transition.py POPULATION
"""
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import curry_ratio as cr
from architecture import GOV, DIVIDEND

RES = os.path.join(HERE, "..", "results")
AI_IR, AI_UR = 0.116, 0.511          # the lab rated from its own filing (Result 54)
CASES = {"central": dict(c=0.3, phi=0.5, rho=0.5, omega=0.8), "harsh": dict(c=0.3, phi=0.0, rho=0.0, omega=0.8), "kind": dict(c=0.3, phi=1.0, rho=1.0, omega=1.0)}


def run(nodes, q, c, phi, rho, omega, stake=0.0, p=cr.DEFAULT, stake_t=0.0):
    """stake: universal dividend share (counted at 0.90). stake_t: share paid as transition income to displaced workers (counted in full)."""
    X = cr.arrays(nodes); gov = np.array([n["id"] in GOV for n in nodes])
    b = np.where(np.isnan(X["b"]), p["b"], X["b"]); a = p["a"]
    C0, IR0, UR, CR0 = cr.score(X, p)
    under = X["W"] * X["ps"]; moved = np.where(gov, 0.0, q * under)
    W_under = under - moved; W_over = X["W"] - under
    OI = X["OI"] + (1 - phi) * (1 - c) * moved                      # saving kept by owners
    G = p.get("g", 0.0) * X["G"]
    C = W_under + W_over + X["T"] + OI + G                          # the sector no longer claims the price cut or the AI bill
    num = W_under + p["pt"] * W_over + X["T"] + X["R"] + b * (OI - X["R"]) + cr.EQ_SHARE * G
    num = num + stake * ((DIVIDEND - b) * (OI - X["R"]) + (DIVIDEND - cr.EQ_SHARE) * G)
    num = num + stake_t * ((1 - b) * (OI - X["R"]) + (1 - cr.EQ_SHARE) * G)
    IR = np.clip(num / np.where(C > 0, C, 1), 0, 1)
    ret = float((C * (a * IR + (1 - a) * UR)).sum()); claim = float(C.sum())
    ai_claim = c * float(moved.sum()); ai_ir = min(1.0, AI_IR + stake * (DIVIDEND - AI_IR) + stake_t * (1 - AI_IR))
    ret += ai_claim * (a * ai_ir + (1 - a) * AI_UR); claim += ai_claim
    lam = float(under.sum() / C0.sum())                              # ordinary pay as a share of today's claim
    new_claim = rho * omega * float(moved.sum()) / lam               # new work, with the economy's average make-up
    ret += new_claim * (ret / claim); claim += new_claim
    price_fall = phi * (1 - c) * float(moved.sum()) / float(C0.sum())
    return dict(ratio=ret / claim, returned=ret, claim=claim, price_fall=price_fall, real_returned=ret / (1 - price_fall))


def solve(f, target):
    if f(1.0) < target: return None
    if f(0.0) >= target: return 0.0
    lo, hi = 0.0, 1.0
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) < target else (lo, mid)
    return hi


def main(pop):
    N = json.load(open(os.path.join(RES, "curry_inputs_sectors_2023.json")))["nodes"]
    base = run(N, 0.0, 0.3, 0.5, 0.5, 0.8)
    out = dict(baseline=dict(ratio=round(base["ratio"], 4), real_returned_per_person=round(base["returned"] * 1e9 / pop)), cases={})
    rnd = lambda v: None if v is None else round(v, 3)
    for name, k in CASES.items():
        out["cases"][name] = dict(parameters=k, by_share={})
        for q in (0.10, 0.25, 0.50):
            r = run(N, q, **k)
            out["cases"][name]["by_share"][str(q)] = dict(
                ratio=round(r["ratio"], 4), price_fall=round(r["price_fall"], 4), claim_bn=round(r["claim"], 1),
                real_returned_per_person=round(r["real_returned"] * 1e9 / pop),
                change_per_person=round((r["real_returned"] - base["returned"]) * 1e9 / pop),
                stake_to_hold_ratio=rnd(solve(lambda s: run(N, q, stake=s, **k)["ratio"], base["ratio"])),
                stake_to_hold_real_value=rnd(solve(lambda s: run(N, q, stake=s, **k)["real_returned"], base["returned"])))
    json.dump(out, open(os.path.join(RES, "transition_v0.60.json"), "w"), indent=1)
    return out


if __name__ == "__main__":
    print(json.dumps(main(float(sys.argv[1])), indent=1))
