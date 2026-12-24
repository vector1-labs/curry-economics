"""Owners' gain by sector from market values of US-listed firms (Result 46).

Reads the Damodaran industry table saved outside the repository (first argument) and the BEA US
implicit price deflator file (second argument), and writes G (billions of 2023 dollars a year)
into results/curry_inputs_sectors_2023.json. Rule and limits are in BRIEF.md.
"""
import json, os, sys
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
Y0, Y1, BASE, YEARS = "2020", "2025", "2023", 5


def industries(path):
    rows = []
    for line in open(path):
        if line.startswith("#") or line.startswith("TOTAL") or not line.strip(): continue
        name, firms, c0, c1, sec = line.rstrip("\n").split("|")
        rows.append(dict(name=name, c0=float(c0), c1=float(c1), sectors=sec.split(",")))
    return rows


def deflator(path):
    d = pd.read_csv(path, encoding="latin-1", dtype=str); us = d[d.GeoName.astype(str).str.strip() == "United States"].iloc[0]
    return {y: float(us[y]) for y in (Y0, Y1, BASE)}


def main(mkt, defl):
    P = deflator(defl); G = {}; tot0 = tot1 = 0.0
    for r in industries(mkt):
        gain = (r["c1"] * P[BASE] / P[Y1] - r["c0"] * P[BASE] / P[Y0]) / YEARS / 1e3   # $bn of 2023 dollars a year
        tot0 += r["c0"]; tot1 += r["c1"]
        for s in r["sectors"]: G[s] = G.get(s, 0.0) + gain / len(r["sectors"])
    fn = os.path.join(HERE, "..", "results", "curry_inputs_sectors_2023.json"); J = json.load(open(fn)); ids = {n["id"] for n in J["nodes"]}
    missing = sorted(set(G) - ids); assert not missing, missing
    for n in J["nodes"]: n["H"]["G"] = round(G.get(n["id"], 0.0), 2)
    J["owners_gain"] = dict(source="Damodaran, NYU Stern, market capitalization by industry (US), 31 Dec 2020 and 31 Dec 2025", unit="$bn of 2023 dollars a year",
                            deflator=P, total=round(sum(G.values()), 1), market_value_start_tn=round(tot0 / 1e6, 2), market_value_end_tn=round(tot1 / 1e6, 2))
    json.dump(J, open(fn, "w"), indent=1)
    return G, J["owners_gain"]


if __name__ == "__main__":
    G, info = main(sys.argv[1], sys.argv[2]); print(info); print(sorted(G.items(), key=lambda kv: -kv[1])[:10])
