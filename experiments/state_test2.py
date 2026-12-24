"""Second state test (Result 44): state-specific Curry ratio against the native abundance index.

Rule in BRIEF.md, fixed before computing. Raw files stay outside the repository; pass
their folder as the first argument. Beyond the files of state_test.py it needs:
SARPP_STATE_2008_2025.csv (BEA price parities), oews_state_may2025.json (BLS OEWS),
health_spend_2020.json (CMS via KFF), cex_income_2023.xlsx (BLS table 1203).
"""
import json, os, sys
import numpy as np, pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import state_test as stt

CAP, US_MEDIAN_WAGE = 127186.0, 52488.0
CEX_COL = 7  # income class $70,000 to $99,999, which holds the median household
BASKET = {"Shelter": 3, "Utilities, fuels, and public services": 4, "Food at home": 2, "Healthcare": 5, "Gasoline and other fuels": 2,
          "Vehicle purchases (net outlay)": 2, "Other vehicle expenses": 5, "Public and other transportation": 5}  # item: price parity line
FIPS = {"01": "Alabama", "02": "Alaska", "04": "Arizona", "05": "Arkansas", "06": "California", "08": "Colorado", "09": "Connecticut", "10": "Delaware", "11": "District of Columbia", "12": "Florida", "13": "Georgia", "15": "Hawaii", "16": "Idaho", "17": "Illinois", "18": "Indiana", "19": "Iowa", "20": "Kansas", "21": "Kentucky", "22": "Louisiana", "23": "Maine", "24": "Maryland", "25": "Massachusetts", "26": "Michigan", "27": "Minnesota", "28": "Mississippi", "29": "Missouri", "30": "Montana", "31": "Nebraska", "32": "Nevada", "33": "New Hampshire", "34": "New Jersey", "35": "New Mexico", "36": "New York", "37": "North Carolina", "38": "North Dakota", "39": "Ohio", "40": "Oklahoma", "41": "Oregon", "42": "Pennsylvania", "44": "Rhode Island", "45": "South Carolina", "46": "South Dakota", "47": "Tennessee", "48": "Texas", "49": "Utah", "50": "Vermont", "51": "Virginia", "53": "Washington", "54": "West Virginia", "55": "Wisconsin", "56": "Wyoming"}


def share_under(med, p90):
    """Share of pay below the cap (first $127,186 of higher earners counted), lognormal through the median and 90th percentile."""
    mu = np.log(med); sg = (np.log(p90) - mu) / stats.norm.ppf(0.9); k = (np.log(CAP) - mu) / sg
    return float(stats.norm.cdf(k - sg) + CAP * (1 - stats.norm.cdf(k)) / np.exp(mu + sg * sg / 2))


def basket(raw):
    c = pd.read_excel(os.path.join(raw, "cex_income_2023.xlsx"), header=None); c0 = c[0].map(lambda v: str(v).strip())
    def mean_of(label):
        i = c0[c0 == label].index[0]
        for j in range(i, i + 4):
            try:
                v = float(c.iloc[j, CEX_COL])
                if not np.isnan(v): return v
            except Exception: pass
        raise KeyError(label)
    return {k: mean_of(k) for k in BASKET}, mean_of("People") - mean_of("Children under 18")


def build(raw):
    D = stt.state_ratios(raw).join(stt.outcomes(raw))
    W = json.load(open(os.path.join(raw, "oews_state_may2025.json")))["out"]
    wg = pd.DataFrame({FIPS[f]: {d: float(W[f + "_" + d]) for d in ("08", "13", "15")} for f in FIPS}).T
    r = stt.bea(os.path.join(raw, "SARPP_STATE_2008_2025.csv")); rpp = r.pivot(index="GeoName", columns="LineCode", values="v") / 100
    H = json.load(open(os.path.join(raw, "health_spend_2020.json")))
    bk, adults = basket(raw)
    D["wage_h"] = wg["08"]; D["needs_cost"] = sum(v * rpp.loc[D.index, BASKET[k]] for k, v in bk.items()) / adults
    D["hours_needs"] = D["needs_cost"] / D["wage_h"]; D["free_life"] = D["le"] - D["hours_needs"] * 45 / 5840
    z = lambda s: (s - s.mean()) / s.std(); D["abund"] = (-z(D["hours_needs"]) + z(D["free_life"])) / 2
    s_us = share_under(US_MEDIAN_WAGE, CAP); D["s"] = [share_under(a, b) for a, b in zip(wg.loc[D.index, "13"], wg.loc[D.index, "15"])]
    le_us = float(np.average(D["le"], weights=D["claim_bn"]))
    D["eh"] = np.minimum(1, stt.E_HEALTH * (H["us"] / pd.Series(H["v"])[D.index]) * (D["le"] / le_us)); D["er"] = np.minimum(1, 25.0 / D["rent"])
    D["curry_mix"] = D["curry"]
    D["curry_pay"] = stt.state_ratios(raw, {s: dict(ps=D.s[s] / s_us) for s in D.index})["curry"]
    D["curry_full"] = stt.state_ratios(raw, {s: dict(ps=D.s[s] / s_us, eh=float(D.eh[s]), er=float(D.er[s])) for s in D.index})["curry"]
    return D, bk, adults


def main(raw):
    D, bk, adults = build(raw)
    def sp(a, b, d=D):
        r, p = stats.spearmanr(d[a], d[b]); return dict(rho=round(float(r), 3), p=round(float(p), 4))
    def partial(a, b, c):
        R = D[[a, b, c]].rank(); res = lambda y: y - np.polyval(np.polyfit(R[c], y, 1), R[c])
        r, _ = stats.pearsonr(res(R[a]), res(R[b])); n = len(R); t = r * np.sqrt((n - 3) / (1 - r * r))
        return dict(rho=round(float(r), 3), p=round(float(2 * stats.t.sf(abs(t), n - 3)), 4))
    D2 = D.drop(["Delaware", "District of Columbia"])
    out = dict(bar="support if rho >= 0.30 and p < 0.05; against if rho <= 0", basket_per_household=bk, adults=round(adults, 2),
               versions={v: dict(vs_index=sp(v, "abund"), partial_output=partial(v, "abund", "gdp_pc"), without_DE_DC=sp(v, "abund", D2),
                                 vs_hours=sp(v, "hours_needs"), vs_free_life=sp(v, "free_life"), range=[round(float(D[v].min()), 3), round(float(D[v].max()), 3)])
                         for v in ("curry_mix", "curry_pay", "curry_full")},
               index_vs_output=sp("abund", "gdp_pc"),
               states={s: {k: round(float(r[k]), 3) for k in ("curry_mix", "curry_full", "needs_cost", "wage_h", "hours_needs", "free_life", "abund")} for s, r in D.iterrows()})
    m = out["versions"]["curry_full"]["vs_index"]
    out["verdict"] = "support" if m["rho"] >= 0.30 and m["p"] < 0.05 else ("against" if m["rho"] <= 0 else "unclear")
    json.dump(out, open(os.path.join(HERE, "..", "results", "state_test2_v0.46.json"), "w"), indent=1)
    return out


if __name__ == "__main__":
    o = main(sys.argv[1]); print(o["versions"]["curry_full"], o["verdict"])
