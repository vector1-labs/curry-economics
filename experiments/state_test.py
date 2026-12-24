"""State test of the Curry ratio against human abundance (Result 43).

Rule and departure are in BRIEF.md, written before outcomes were compared.
Raw files stay outside the repository; pass their folder as the first argument.
Needs: SAGDP2/3/4/7 and SARPI state CSVs (BEA), hstpov19.xlsx (Census),
state_outcomes_partial.json (CDC life expectancy, rent share of income).
"""
import json, os, sys
import numpy as np, pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import curry_ratio as cr

YEAR = "2023"
E_HEALTH, E_RENT, E_HS = 0.50, 0.806, 0.956  # national outcome factors (Results 41, 42)
REGIONS = {"United States", "New England", "Mideast", "Great Lakes", "Plains", "Southeast", "Southwest", "Rocky Mountain", "Far West"}
MAP = {"111-112": "111CA", "113-115": "113FF", "211": "211", "212": "212", "213": "213", "22": "22", "23": "23", "321": "321", "327": "327", "331": "331", "332": "332", "333": "333", "334": "334", "335": "335", "3361-3363": "3361MV", "3364-3366,3369": "3364OT", "337": "337", "339": "339",
       "311-312": "311FT", "313-314": "313TT", "315-316": "315AL", "322": "322", "323": "323", "324": "324", "325": "325", "326": "326", "42": "42", "441": "441", "445": "445", "452": "452", "455": "452", "481": "481", "482": "482", "483": "483", "484": "484", "485": "485", "486": "486", "487-488,492": "487OS", "493": "493",
       "511": "511", "512": "512", "515,517": "513", "518-519": "514", "521-522": "521CI", "523": "523", "524": "524", "525": "525", "531": "RE", "532-533": "532RL", "5411": "5411", "5415": "5415", "5412-5414,5416-5419": "5412OP", "55": "55", "561": "561", "562": "562", "61": "61", "621": "621", "622": "622", "623": "623", "624": "624", "711-712": "711AS", "713": "713", "721": "721", "722": "722", "81": "81"}


def bea(path):
    d = pd.read_csv(path, encoding="latin-1", dtype=str)
    d = d[d.GeoName.notna() & d.LineCode.notna()].copy()
    d["GeoName"] = d.GeoName.str.strip().str.replace("*", "", regex=False).str.strip()
    d["LineCode"] = d.LineCode.astype(int)
    d["cls"] = d.IndustryClassification.str.strip()
    d["v"] = pd.to_numeric(d[YEAR], errors="coerce")
    return d


def state_ratios(raw, adj=None):
    """adj: optional {state: dict(ps=multiplier on pay share under the cap, eh=state health outcome factor, er=state rented-housing outcome factor)}."""
    comp, taxn, gos = (bea(os.path.join(raw, f"SAGDP{k}__ALL_AREAS_1997_2025.csv")) for k in (4, 3, 7))
    for t in (comp, taxn, gos):
        t["v"] = t.v / 1e6
    lines = {}
    for r in comp[comp.GeoName == "Kansas"].itertuples():
        d = r.Description.strip()
        if r.cls in MAP: lines[r.LineCode] = MAP[r.cls]
        elif d == "Federal civilian": lines[r.LineCode] = "GFGN"
        elif d == "Military": lines[r.LineCode] = "GFGD"
        elif d == "State and local": lines[r.LineCode] = "GSL"
        elif "Other retail" in d: lines[r.LineCode] = "4A0"
    G = json.load(open(os.path.join(HERE, "..", "results", "curry_inputs_sectors_2023.json")))
    N = {n["id"]: n for n in G["nodes"]}
    X = cr.arrays(G["nodes"]); C, IR, UR, CR = cr.score(X, dict(cr.DEFAULT, g=0.0))  # state accounts carry no owners' gain
    ix = {n["id"]: i for i, n in enumerate(G["nodes"])}
    b_all = np.where(np.isnan(X["b"]), cr.DEFAULT["b"], X["b"])

    def par(sid):
        grp = {"RE": ["HS", "ORE"], "GSL": ["GSLG", "GSLE"]}.get(sid, [sid])
        w = np.array([C[ix[g]] for g in grp]); w = w / w.sum()
        f = lambda arr: float(sum(w[j] * arr[ix[g]] for j, g in enumerate(grp)))
        S = sum(N[g]["L"]["sur"] for g in grp); OI = sum(X["OI"][ix[g]] for g in grp); R = sum(X["R"][ix[g]] for g in grp)
        parts = {g: float(w[j] * UR[ix[g]]) for j, g in enumerate(grp)}
        return dict(oi_s=OI / S if S > 0 else 0.0, r_oi=R / OI if OI > 0 else 0.0, ps=f(X["ps"]), b=f(b_all), UR=f(UR), parts=parts)

    PAR = {s: par(s) for s in set(lines.values())}
    states = [s for s in sorted(comp.GeoName.unique()) if s not in REGIONS]
    piv = lambda t: t[t.LineCode.isin(lines)].pivot(index="GeoName", columns="LineCode", values="v")
    Wc, Wt, Wg = piv(comp), piv(taxn), piv(gos)
    us = {k: (Wc.loc["United States", k], Wt.loc["United States", k], Wg.loc["United States", k]) for k in lines}
    tot = lambda t, s: float(t[(t.GeoName == s) & (t.LineCode == 1)].v.iloc[0])
    rows = []
    for s in states:
        c, t, g = Wc.loc[s].copy(), Wt.loc[s].copy(), Wg.loc[s].copy()
        for ser, tab, j in ((c, comp, 0), (t, taxn, 1), (g, gos, 2)):
            m = ser.isna()
            if m.any():  # suppressed cells: spread the gap in proportion to national values
                wts = np.array([max(us[k][j], 0) for k in ser.index[m]])
                ser[m] = (tot(tab, s) - ser.sum(skipna=True)) * wts / wts.sum() if wts.sum() > 0 else 0.0
        num = den = 0.0
        for k, sid in lines.items():
            p = PAR[sid]; W = max(c[k], 0); T = t[k]; OI = max(g[k], 0) * p["oi_s"]; R = OI * p["r_oi"]; Cl = W + T + OI
            if Cl <= 0: continue
            q = (adj or {}).get(s, {}); ps = min(1.0, p["ps"] * q.get("ps", 1.0)); ur = p["UR"]
            if sid in ("621", "622", "623") and "eh" in q: ur = ur * q["eh"] / E_HEALTH
            if sid == "RE" and "er" in q:
                e_hs = 1 - (1 - q["er"]) * (1 - E_HS) / (1 - E_RENT)
                ur = p["parts"]["HS"] * e_hs / E_HS + p["parts"]["ORE"] * q["er"] / E_RENT
            IRs = min(1, (W * ps + T + R + p["b"] * (OI - R)) / Cl)
            num += Cl * (0.5 * IRs + 0.5 * ur); den += Cl
        rows.append(dict(state=s, curry=num / den, claim_bn=den))
    return pd.DataFrame(rows).set_index("state")


def outcomes(raw):
    O = json.load(open(os.path.join(raw, "state_outcomes_partial.json")))
    ser = lambda d: pd.Series({str(k).strip(): float(v) for k, v in d.items()})
    r = bea(os.path.join(raw, "SARPI_STATE_2008_2025.csv"))
    tot = r[r.LineCode == 1].set_index("GeoName").v; pc = r[r.LineCode == 2].set_index("GeoName").v
    x = pd.read_excel(os.path.join(raw, "hstpov19.xlsx"), header=None)
    start = {str(v).strip()[:4]: i for i, v in enumerate(x[0]) if str(v).strip()[:4].isdigit() and len(str(v).strip()) < 12}
    def pov(y):
        b = x.iloc[start[y] + 2:start[y] + 53, [0, 4]]; return pd.Series(b[4].astype(float).values, index=b[0].astype(str).str.strip())
    g = bea(os.path.join(raw, "SAGDP2__ALL_AREAS_1997_2025.csv")); gdp = g[g.LineCode == 1].set_index("GeoName").v
    pop = tot * 1e6 / pc
    return pd.DataFrame({"le": ser(O["life_expectancy_2021"]), "rent": ser(O["rent_share_2023"]), "pov": pd.concat([pov("2022"), pov("2023"), pov("2024")], axis=1).mean(axis=1), "inc": pc, "gdp_pc": gdp * 1e6 / pop})


def main(raw):
    D = state_ratios(raw).join(outcomes(raw), how="left")
    z = lambda s: (s - s.mean()) / s.std()
    D["comp4"] = (z(D["le"]) - z(D["pov"]) + z(D["inc"]) - z(D["rent"])) / 4
    D["comp3"] = (z(D["le"]) - z(D["pov"]) - z(D["rent"])) / 3
    def sp(a, b, d=D):
        r, p = stats.spearmanr(d[a], d[b]); return dict(rho=round(float(r), 3), p=round(float(p), 4))
    def partial(a, b, c):
        R = D[[a, b, c]].rank(); res = lambda y: y - np.polyval(np.polyfit(R[c], y, 1), R[c])
        r, _ = stats.pearsonr(res(R[a]), res(R[b])); n = len(R); t = r * np.sqrt((n - 3) / (1 - r * r))
        return dict(rho=round(float(r), 3), p=round(float(2 * stats.t.sf(abs(t), n - 3)), 4))
    out = dict(year=YEAR, n=len(D), bar="support if rho >= 0.30 and p < 0.05; against if rho <= 0",
               main=sp("curry", "comp4"), three_measure=sp("curry", "comp3"),
               partial_output=partial("curry", "comp4", "gdp_pc"),
               without_DE_DC=sp("curry", "comp4", D.drop(["Delaware", "District of Columbia"])),
               each={c: sp("curry", c) for c in ("le", "pov", "inc", "rent", "gdp_pc")},
               output_vs_composite=sp("gdp_pc", "comp4"),
               ratio_range=[round(float(D.curry.min()), 3), round(float(D.curry.max()), 3)], ratio_sd=round(float(D.curry.std()), 4),
               states={s: dict(curry=round(float(r.curry), 4), comp4=round(float(r.comp4), 3)) for s, r in D.iterrows()})
    out["verdict"] = "support" if out["main"]["rho"] >= 0.30 and out["main"]["p"] < 0.05 else ("against" if out["main"]["rho"] <= 0 else "unclear")
    json.dump(out, open(os.path.join(HERE, "..", "results", "state_test_v0.45.json"), "w"), indent=1)
    return out


if __name__ == "__main__":
    o = main(sys.argv[1]); print({k: o[k] for k in ("main", "three_measure", "partial_output", "without_DE_DC", "verdict")})
