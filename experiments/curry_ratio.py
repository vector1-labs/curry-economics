"""The Curry ratio: value returned to humans over value claimed from them, by sector.

Inputs: results/curry_inputs_sectors_2023.json (71 sectors) and results/curry_inputs_detail_2017.json
(398 sub-industries). Each node carries H (pay W, taxes T, owner income OI, net reinvestment R, share of
pay at or below the national top-tenth wage level ps) and A (judged need n, data-based need nd, zero-sum
share z, harm h, and an owner-income share b where one is set for the sector).

  claim           C  = W + T + max(OI, 0) + g*G      (G: owners' gain in market value, sectors only; losses in market value are not counted)
  income return   IR = (W*ps + pt*W*(1-ps) + T + R + b*(OI - R) + 0.116*g*G) / C
  use return      UR = need * outcome factor * (1 - zero-sum) * (1 - harm * (1 - hn * need))
                  (hn = 1: the benefit of an essential good is taken to exceed its price by 1 / (1 - need), so harm cancels less of it; hn = 0: the old form)
  Curry ratio     CR = a*IR + (1-a)*UR          rating = 1 + 9*(1 - CR), from 1 to 10

Every assumption is a parameter. `robustness` redraws them all and reports how stable each node's
ratio and its place in the top ten are. How the inputs were built from the source tables is recorded in
BRIEF.md and README Results 34 to 38; that construction is not yet a single script.

Run: python3 experiments/curry_ratio.py
"""
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT = dict(a=0.5, b=0.12, pt=0.0, nd=0.0, mn=1.0, mz=1.0, mh=1.0, oe=1.0, g=1.0, hn=1.0)
EQ_SHARE = 0.116  # share of corporate equities held by the bottom 90 percent of households (Fed DFA, 2026 Q3)


def arrays(nodes):
    g = lambda f: np.array([f(n) for n in nodes], float)
    return dict(W=g(lambda n: n["H"]["W"]), T=g(lambda n: n["H"]["T"]), OI=g(lambda n: max(n["H"]["OI"], 0)),
                R=g(lambda n: min(max(n["H"]["R"], 0), max(n["H"]["OI"], 0))), ps=g(lambda n: n["H"].get("ps", 1.0)),
                n=g(lambda n: n["A"]["n"]), nd=g(lambda n: n["A"].get("nd", n["A"]["n"])), z=g(lambda n: n["A"]["z"]),
                h=g(lambda n: n["A"]["h"]), G=g(lambda n: max(n["H"].get("G", 0.0), 0.0)), e=g(lambda n: n["A"].get("e", 1.0)), b=g(lambda n: np.nan if n["A"].get("b") is None else n["A"]["b"]))


def score(X, p=DEFAULT, dn=0.0, dz=0.0, dh=0.0, db=1.0):
    """Curry ratio for every node. dn, dz, dh shift each node's judged numbers; db scales sector-specific b."""
    b = np.where(np.isnan(X["b"]), p["b"], np.clip(X["b"] * db, 0, 1))
    C0 = X["W"] + X["T"] + X["OI"]
    C = np.maximum(C0 + p.get("g", 0.0) * X["G"], 0.5 * C0); Ge = C - C0
    IR = np.clip((X["W"] * X["ps"] + p["pt"] * X["W"] * (1 - X["ps"]) + X["T"] + X["R"] + b * (X["OI"] - X["R"]) + EQ_SHARE * Ge) / np.where(C > 0, C, 1), 0, 1)
    base = np.clip((1 - p["nd"]) * X["n"] + p["nd"] * X["nd"] + dn, 0, 1)
    need = (1 - np.minimum(1, p["mn"] * (1 - base))) * (1 - p.get("oe", 1.0) * (1 - X["e"]))
    zs = np.clip(p["mz"] * X["z"] + dz, 0, 1)
    hm = np.clip(p["mh"] * X["h"] + dh, 0, 1)
    UR = need * (1 - zs) * (1 - hm * (1 - p.get("hn", 0.0) * base))   # harm is weighed against how essential the output is
    CR = p["a"] * IR + (1 - p["a"]) * UR
    return C, IR, UR, CR


def robustness(nodes, draws=2000, seed=20261223, min_claim=0.0, top=10):
    """Redraw every assumption. Returns per node: 5th, 50th, 95th percentile of the ratio and the share of
    draws in which it is among the `top` lowest ratios (of nodes with claim >= min_claim)."""
    rng = np.random.default_rng(seed)
    X = arrays(nodes); k = len(nodes)
    C0 = score(X)[0]; ok = C0 >= min_claim
    crs = np.empty((draws, k)); intop = np.zeros(k)
    for d in range(draws):
        p = dict(a=rng.uniform(.3, .7), b=rng.uniform(.10, .26), pt=rng.uniform(0, .5), nd=rng.uniform(0, 1),
                 mn=rng.uniform(.5, 1.5), mz=rng.uniform(.5, 1.5), mh=rng.uniform(.5, 1.5), oe=rng.uniform(0, 1), g=rng.uniform(0, 1), hn=rng.uniform(0, 1))
        C, IR, UR, CR = score(X, p, dn=rng.uniform(-.10, .10, k), dz=rng.uniform(-.10, .10, k), dh=rng.uniform(-.05, .05, k), db=rng.uniform(.7, 1.3))
        crs[d] = CR
        rating = np.clip(np.round(1 + 9 * (1 - CR)), 1, 10); ext = C * (1 - CR)
        order = np.lexsort((-ext, -rating)); order = [i for i in order if ok[i]][:top]
        intop[order] += 1
    q = np.percentile(crs, [5, 50, 95], axis=0)
    return q[0], q[1], q[2], intop / draws


def with_levy(nodes, rate, p=DEFAULT, dividend_share=0.90):
    """Curry ratios after a levy on owner income net of reinvestment, paid out as an equal dividend.
    `rate` is a dict {node id: levy rate} or one number for all nodes. Static: no behavioural response."""
    X = arrays(nodes)
    r = np.array([rate.get(n["id"], 0.0) if isinstance(rate, dict) else rate for n in nodes], float)
    b = np.where(np.isnan(X["b"]), p["b"], X["b"])
    C, IR, UR, CR = score(X, p)
    levy = r * (X["OI"] - X["R"])
    IR2 = np.minimum(1, IR + levy * (dividend_share - b) / np.where(C > 0, C, 1))
    CR2 = p["a"] * IR2 + (1 - p["a"]) * UR
    return C, CR, CR2, levy


def system_ratio(C, CR):
    return float(1 - (C * (1 - CR)).sum() / C.sum())


def main():
    out = {}
    for name, fn, mc in (("sectors", "curry_inputs_sectors_2023.json", 0.0), ("detail", "curry_inputs_detail_2017.json", 20.0)):
        G = json.load(open(os.path.join(HERE, "..", "results", fn))); N = G["nodes"]
        C, IR, UR, CR = score(arrays(N)); lo, med, hi, pt = robustness(N, min_claim=mc)
        rows = [dict(id=n["id"], name=n["name"], claim=round(float(C[i]), 1), curry=round(float(CR[i]), 3), income_return=round(float(IR[i]), 3),
                     use_return=round(float(UR[i]), 3), rating=int(np.clip(round(1 + 9 * (1 - CR[i])), 1, 10)), not_returned=round(float(C[i] * (1 - CR[i])), 1),
                     curry_p5=round(float(lo[i]), 3), curry_p50=round(float(med[i]), 3), curry_p95=round(float(hi[i]), 3), share_in_top10=round(float(pt[i]), 3)) for i, n in enumerate(N)]
        rows.sort(key=lambda r: r["curry"])
        out[name] = rows
        print(f"{name}: {len(N)} nodes, claim ${C.sum()/1e3:.2f}tn, not returned ${(C*(1-CR)).sum()/1e3:.2f}tn, economy-wide Curry ratio {1-(C*(1-CR)).sum()/C.sum():.3f}")
        for r in [r for r in rows if r["claim"] >= mc][:12]:
            print(f"  {r['name'][:52]:52s} curry {r['curry']:.2f} [{r['curry_p5']:.2f}-{r['curry_p95']:.2f}] rating {r['rating']} in top ten in {100*r['share_in_top10']:.0f}% of draws")
        always = [r["name"] for r in rows if r["share_in_top10"] >= .9]; print("  in the top ten in at least 90% of draws:", always)
    json.dump(out, open(os.path.join(HERE, "..", "results", "curry_ratio_v0.56.json"), "w"), indent=1)
    return out


if __name__ == "__main__":
    main()
