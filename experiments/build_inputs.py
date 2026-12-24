"""One script from the source tables to the Curry inputs for the 71 sectors (Result 48).

Measured inputs are rebuilt from the raw public tables; judged inputs are read from
results/judgments_sectors.json; the share of pay under the cap is read from
results/pay_share_v0.39.json (built earlier from the BLS wage file, Result 37; that step is
not repeated here). Raw tables stay outside the repository.

  python3 experiments/build_inputs.py BEA_FOLDER [MARKET_VALUE_FILE DEFLATOR_FILE]

BEA_FOLDER holds Summary_Use_2023_PRO_AfterRedef_17sch.rda, Summary_IndustryCodeName_2017.rda,
Summary_ValueAddedCodeName_2017.rda and the fixed-asset workbooks detailnonres_stk1/dep1/inv1.xlsx.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from economy_capital import MAP, totals

YEAR, NORMAL_RETURN, HOUSING_OWNER_SHARE = 2023, 0.06, 0.7
GOVERNMENT = ("GFGD", "GFGN", "GFE", "GSLG", "GSLE")
RES = os.path.join(HERE, "..", "results")


def use_table(bea):
    import pyreadr
    rd = lambda name: list(pyreadr.read_r(os.path.join(bea, name + ".rda")).values())[0]
    use = rd(f"Summary_Use_{YEAR}_PRO_AfterRedef_17sch").fillna(0.0)
    names = rd("Summary_IndustryCodeName_2017"); names = dict(zip(names.iloc[:, 0], names.iloc[:, 1]))
    va = list(rd("Summary_ValueAddedCodeName_2017").iloc[:, 0])
    inds = [c for c in use.columns if c in use.index and c in names]
    comp, tax, gos = (use.loc[r, inds].astype(float) for r in va)
    return inds, names, comp / 1e3, tax / 1e3, gos / 1e3            # billions of dollars


def measured(bea):
    inds, names, comp, tax, gos = use_table(bea)
    stock, dep, inv = (totals(os.path.join(bea, f"detailnonres_{k}1.xlsx")) for k in ("stk", "dep", "inv"))
    ps = json.load(open(os.path.join(RES, "pay_share_v0.39.json")))["share_by_sector"]
    out = {}
    for c in inds:
        W, T, S = float(comp[c]), float(tax[c]), float(gos[c]); L = dict(wag=W, tx=T, sur=S)
        if c in GOVERNMENT:
            OI, R = 0.0, 0.0                                      # government has no owners
        elif c == "HS":
            OI, R = HOUSING_OWNER_SHARE * S, 0.0                  # housing: 70 percent of surplus counted as owner income
        else:
            sh = MAP[c]
            K = sum((stock[s][YEAR - 1] + stock[s][YEAR]) / 2 for s in sh) / 1e3
            D = sum(dep[s][YEAR] for s in sh) / 1e3; I = sum(inv[s][YEAR] for s in sh) / 1e3
            exc = S - D - NORMAL_RETURN * K
            R = min(max(I - D, 0.0), max(exc, 0.0)); OI = S - D
            L.update(K=K, dep=D, norm=NORMAL_RETURN * K, exc=exc, inv=I, reinv=R)
        out[c] = dict(name=names[c], H=dict(W=W, T=T, OI=OI, R=R, ps=ps.get(c, 1.0)), L=L)
    return out


def build(bea, market=None, deflator=None):
    M = measured(bea); Jd = json.load(open(os.path.join(RES, "judgments_sectors.json")))["sectors"]
    missing = sorted(set(M) ^ set(Jd)); assert not missing, missing
    nodes = [dict(id=c, name=M[c]["name"], short=Jd[c]["short"], fam=Jd[c]["fam"], H={k: round(v, 4) for k, v in M[c]["H"].items()},
                  L={k: round(v, 2) for k, v in M[c]["L"].items()}, A=Jd[c]["A"]) for c in M]
    return nodes


def compare(nodes, tol=0.1):
    """Largest difference from the inputs file in use, per field (billions of dollars; ps as a share)."""
    cur = {n["id"]: n for n in json.load(open(os.path.join(RES, "curry_inputs_sectors_2023.json")))["nodes"]}
    worst = {}
    for n in nodes:
        for k in ("W", "T", "OI", "R", "ps"):
            d = abs(n["H"][k] - cur[n["id"]]["H"][k])
            if d > worst.get(k, (0, ""))[0]: worst[k] = (round(d, 4), n["id"])
    return worst, all(v[0] <= tol for v in worst.values())


if __name__ == "__main__":
    nodes = build(sys.argv[1])
    worst, ok = compare(nodes)
    json.dump(dict(year=YEAR, nodes=nodes), open(os.path.join(RES, "curry_inputs_sectors_2023_rebuilt.json"), "w"), indent=1)
    print(len(nodes), "sectors rebuilt; largest differences from the file in use:", worst, "; within rounding:", ok)
