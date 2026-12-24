"""Value returned per person, and the test over time (Result 45).

Value returned per person = claim per resident x Curry ratio. Rule for the test is in
BRIEF.md, fixed before any change over time was computed. Raw files stay outside the
repository; pass their folder as the first argument (same files as state_test.py).
"""
import json, os, sys
import numpy as np, pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import state_test as stt

START, END = ("1998", "1999", "2000"), ("2022", "2023", "2024")


def poverty_table(raw):
    x = pd.read_excel(os.path.join(raw, "hstpov19.xlsx"), header=None)
    start = {str(v).strip()[:4]: i for i, v in enumerate(x[0]) if str(v).strip()[:4].isdigit() and len(str(v).strip()) < 12}
    def block(y):
        b = x.iloc[start[y] + 2:start[y] + 53, [0, 1, 4]]
        return pd.DataFrame({"pop": b[1].astype(float).values * 1e3, "pov": b[4].astype(float).values}, index=b[0].astype(str).str.strip())
    return block


def year_frame(raw, y, block):
    stt.YEAR = y
    D = stt.state_ratios(raw)
    g = stt.bea(os.path.join(raw, "SAGDP2__ALL_AREAS_1997_2025.csv")); nom = g[g.LineCode == 1].set_index("GeoName").v
    q = stt.bea(os.path.join(raw, "SAGDP9__ALL_AREAS_1997_2025.csv")); real = q[q.LineCode == 1].set_index("GeoName").v
    D = D.join(block(y)); D["defl"] = real[D.index] / nom[D.index]
    D["out_pp"] = real[D.index] * 1e6 / D["pop"]                       # real output per person, 2017 dollars
    D["claim_pp"] = D["claim_bn"] * 1e9 * D["defl"] / D["pop"]          # real claim per person
    D["value_pp"] = D["claim_pp"] * D["curry"]                          # value returned per person
    D["nom_value_pp"] = D["claim_bn"] * 1e9 * D["curry"] / D["pop"]
    return D[["curry", "pov", "out_pp", "claim_pp", "value_pp", "nom_value_pp", "pop", "claim_bn"]]


def main(raw):
    block = poverty_table(raw)
    win = lambda ys: sum(year_frame(raw, y, block) for y in ys) / len(ys)
    A, B = win(START), win(END)
    stt.YEAR = "2023"; now = year_frame(raw, "2023", block)
    d = pd.DataFrame({"d_ratio": B.curry - A.curry, "d_pov_better": -(B["pov"] - A["pov"]),
                      "d_out": np.log(B.out_pp / A.out_pp), "d_value": np.log(B.value_pp / A.value_pp)})
    def sp(a, b):
        r, p = stats.spearmanr(d[a], d[b]); return dict(rho=round(float(r), 3), p=round(float(p), 4))
    def partial(a, b, c):
        R = d[[a, b, c]].rank(); res = lambda y: y - np.polyval(np.polyfit(R[c], y, 1), R[c])
        r, _ = stats.pearsonr(res(R[a]), res(R[b])); n = len(R); t = r * np.sqrt((n - 3) / (1 - r * r))
        return dict(rho=round(float(r), 3), p=round(float(2 * stats.t.sf(abs(t), n - 3)), 4))
    m = partial("d_ratio", "d_pov_better", "d_out")
    us = lambda F, col: float(np.average(F[col], weights=F["pop"]))
    out = dict(windows=[list(START), list(END)], n=len(d), bar="partial rho >= 0.30 and p < 0.05 supports; <= 0 is against; between is unclear",
               main_partial_ratio_given_output=m,
               verdict="support" if m["rho"] >= 0.30 and m["p"] < 0.05 else ("against" if m["rho"] <= 0 else "unclear"),
               simple=dict(value_vs_poverty=sp("d_value", "d_pov_better"), output_vs_poverty=sp("d_out", "d_pov_better"), ratio_vs_poverty=sp("d_ratio", "d_pov_better"), ratio_vs_output=sp("d_ratio", "d_out")),
               us=dict(ratio_start=round(float(np.average(A.curry, weights=A.claim_bn)), 4), ratio_end=round(float(np.average(B.curry, weights=B.claim_bn)), 4),
                       value_pp_start_2017usd=round(us(A, "value_pp")), value_pp_end_2017usd=round(us(B, "value_pp")),
                       out_pp_start_2017usd=round(us(A, "out_pp")), out_pp_end_2017usd=round(us(B, "out_pp")),
                       poverty_start=round(us(A, "pov"), 2), poverty_end=round(us(B, "pov"), 2),
                       value_pp_2023_current_usd=round(us(now, "nom_value_pp")), claim_pp_2023_current_usd=round(float(now.claim_bn.sum() * 1e9 / now["pop"].sum()))),
               states_2023={s: dict(value_pp=round(float(r.nom_value_pp)), curry=round(float(r.curry), 3)) for s, r in now.iterrows()},
               changes={s: {k: round(float(v), 4) for k, v in r.items()} for s, r in d.iterrows()})
    json.dump(out, open(os.path.join(HERE, "..", "results", "value_returned_v0.47.json"), "w"), indent=1)
    return out


if __name__ == "__main__":
    o = main(sys.argv[1]); print(o["main_partial_ratio_given_output"], o["verdict"], o["simple"], o["us"])
