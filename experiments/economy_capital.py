"""Result 27: setting each industry's surplus against the capital it owns, 2017 to 2023.

Follows Results 25 and 26. Adds the Bureau of Economic Analysis detailed fixed-assets table of net stocks at
current cost by industry (`detailnonres_stk1.xlsx`, private nonresidential equipment, structures and
intellectual property, millions of dollars), kept in data/econ/bea.

Plan, fixed in BRIEF.md before this file was opened, and one change to it. The plan was excess surplus =
surplus minus depreciation minus a normal return on the net stock, under normal rates of 4%, 6% and 8%. The
depreciation table is a separate file that has not been fetched. So this script does the full calculation only
if `detailnonres_dep1.xlsx` is present. Without it, it reports what needs no depreciation: capital per dollar
of output, and the gross return (surplus divided by capital, averaged over the start and end of the year).

Mapping. The fixed-assets industries match the 71 summary industries one to one, except: electric power, gas
distribution and water systems are added into utilities; food with beverage and tobacco; medical equipment
with other manufacturing; the two wholesale groups; Federal Reserve banks with the three credit groups;
insurance carriers with agencies. Housing and government are left out: residential and government capital
are not in this file.

What the gross return can and cannot say, written before the run. A high gross return means surplus is large
next to recorded capital. That can be market power or legal protection. It can also be capital the accounts do
not record (brands, organization, land), short-lived assets that need a high gross return to pay for their
wear, or owners' labour: in industries of partnerships and sole proprietors (legal services, farms, medical
and dental practices, construction trades) much of "surplus" is the owners' own pay.

Run: python3 experiments/economy_capital.py
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

BEA = "/home/claude/data/econ/bea/"
YEARS = range(2017, 2024)
MAP = {"111CA": ["110C"], "113FF": ["113F"], "211": ["2110"], "212": ["2120"], "213": ["2130"], "22": ["2211", "2212", "2213"], "23": ["2300"],
       "321": ["3210"], "327": ["3270"], "331": ["3310"], "332": ["3320"], "333": ["3330"], "334": ["3340"], "335": ["3350"], "3361MV": ["336M"],
       "3364OT": ["336O"], "337": ["3370"], "339": ["3380", "3390"], "311FT": ["3110", "3120"], "313TT": ["313T"], "315AL": ["315A"], "322": ["3220"],
       "323": ["3230"], "324": ["3240"], "325": ["3250"], "326": ["3260"], "42": ["4210", "4220"], "441": ["4410"], "445": ["4450"], "452": ["4520"],
       "4A0": ["442R"], "481": ["4810"], "482": ["4820"], "483": ["4830"], "484": ["4840"], "485": ["4850"], "486": ["4860"], "487OS": ["487S"],
       "493": ["4930"], "511": ["5110"], "512": ["5120"], "513": ["5130"], "514": ["5140"], "521CI": ["5210", "5221", "5223", "5229"], "523": ["5230"],
       "524": ["524A", "5243"], "525": ["5250"], "ORE": ["5310"], "532RL": ["5320"], "5411": ["5411"], "5415": ["5415"], "5412OP": ["5412"], "55": ["5500"],
       "561": ["5610"], "562": ["5620"], "61": ["6100"], "621": ["6210"], "622": ["622H"], "623": ["6230"], "624": ["6240"], "711AS": ["711A"],
       "713": ["7130"], "721": ["7210"], "722": ["7220"], "81": ["8100"]}


def totals(path):
    """{sheet: {year: total of equipment, structures and intellectual property}} in millions of dollars."""
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    out = {}
    for s in wb.sheetnames:
        if s in ("readme", "Datasets"):
            continue
        rows = list(wb[s].iter_rows(values_only=True))
        header = next(r for r in rows if r[0] and str(r[0]).strip() == "Asset Codes")
        years = {int(str(c)): i for i, c in enumerate(header) if c is not None and str(c).strip().isdigit()}
        tot = [r for r in rows if r[1] and str(r[1]).strip().upper().startswith("TOTAL")]
        out[s] = {"parts": [str(r[1]).strip() for r in tot], **{y: sum(float(r[i] or 0) for r in tot) for y, i in years.items()}}
    return out


def main(out_path="results/economy_capital_v0.29.json"):
    import economy_trend as T
    names = T.read("Summary_IndustryCodeName_2017"); names = dict(zip(names.iloc[:, 0], names.iloc[:, 1]))
    va = list(T.read("Summary_ValueAddedCodeName_2017").iloc[:, 0])
    fd = T.read("Summary_FinalDemandCodeName_2017")
    pce = [c for c, nm in zip(fd.iloc[:, 0], fd.iloc[:, 1]) if "ersonal consumption" in nm][0]
    io = {y: T.one_year(y, names, va, pce)[0] for y in YEARS}
    stock = totals(BEA + "detailnonres_stk1.xlsx")
    print("parts added for each industry:", sorted({tuple(v["parts"]) for v in stock.values()}))
    unused = sorted(set(stock) - {s for v in MAP.values() for s in v})
    print("fixed-assets sheets not mapped:", unused, "; input-output industries without capital here:", sorted(set(io[2023]) - set(MAP)))
    dep_path = BEA + "detailnonres_dep1.xlsx"
    dep = totals(dep_path) if os.path.exists(dep_path) else None
    rows = []
    for code, sheets in MAP.items():
        per = []
        for y in YEARS:
            k = sum((stock[s][y - 1] + stock[s][y]) / 2 for s in sheets)
            r = io[y][code]
            row = {"year": y, "capital": k, "surplus": r["surplus"], "output": r["output"], "gross_return": r["surplus"] / k, "capital_per_output": k / r["output"]}
            if dep:
                d = sum(dep[s][y] for s in sheets)
                row["depreciation"] = d
                for rate in (0.04, 0.06, 0.08):
                    row[f"excess_at_{int(rate * 100)}"] = r["surplus"] - d - rate * k
            per.append(row)
        med = lambda key: sorted(p[key] for p in per)[len(per) // 2]
        rec = {"code": code, "industry": names[code], "output_2023": per[-1]["output"], "surplus_2023": per[-1]["surplus"], "capital_2023": per[-1]["capital"],
               "kept_2023": per[-1]["surplus"] / per[-1]["output"], "capital_per_output": med("capital_per_output"),
               "gross_return_median": med("gross_return"), "gross_return_min": min(p["gross_return"] for p in per), "gross_return_max": max(p["gross_return"] for p in per)}
        if dep:
            for rate in (4, 6, 8):
                rec[f"excess_share_of_output_at_{rate}"] = sorted(p[f"excess_at_{rate}"] / p["output"] for p in per)[len(per) // 2]
                rec[f"excess_2023_at_{rate}"] = per[-1][f"excess_at_{rate}"]
        rows.append(rec)
    tot_k = sum(r["capital_2023"] for r in rows); tot_s = sum(r["surplus_2023"] for r in rows)
    mid = sorted(r["gross_return_median"] for r in rows)[len(rows) // 2]
    print(f"\n{len(rows)} industries; capital in 2023 ${tot_k/1e6:.1f} trillion, surplus ${tot_s/1e6:.1f} trillion; overall gross return {tot_s/tot_k:.1%}; median industry {mid:.1%}")

    def line(r):
        s = (f"  {r['industry'][:50]:50s} kept {r['kept_2023']:5.1%}  capital per $ of output {r['capital_per_output']:5.2f}  gross return {r['gross_return_median']:6.1%}"
             f" (low {r['gross_return_min']:6.1%}, high {r['gross_return_max']:6.1%})  surplus 2023 ${r['surplus_2023']/1000:5.0f}bn")
        if dep:
            s += "  excess share of output at 4/6/8%: " + " / ".join(f"{r[f'excess_share_of_output_at_{k}']:.1%}" for k in (4, 6, 8))
        return s
    print("\nThe industries that kept the largest share (Result 26), now with their capital")
    for r in sorted(rows, key=lambda r: -r["kept_2023"])[:14]:
        print(line(r))
    print("\nHighest gross return on recorded capital, industries with surplus of $50 billion or more in 2023")
    for r in sorted([r for r in rows if r["surplus_2023"] >= 50000], key=lambda r: -r["gross_return_median"])[:14]:
        print(line(r))
    print("\nLowest gross return on recorded capital, industries with output of $100 billion or more")
    for r in sorted([r for r in rows if r["output_2023"] >= 100000], key=lambda r: r["gross_return_median"])[:8]:
        print(line(r))
    if dep:
        for rate in (4, 6, 8):
            print(f"\nLargest excess surplus in 2023 dollars at a normal return of {rate}%")
            for r in sorted(rows, key=lambda r: -r[f"excess_2023_at_{rate}"])[:12]:
                print(f"  {r['industry'][:50]:50s} ${r[f'excess_2023_at_{rate}']/1000:6.0f}bn  ({r[f'excess_share_of_output_at_{rate}']:.1%} of output, median year)")
    res = {"depreciation_file_present": bool(dep), "overall_gross_return_2023": tot_s / tot_k, "median_industry_gross_return": mid, "rows": rows}
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    json.dump(res, open(out_path, "w"), indent=1)
    return res


if __name__ == "__main__":
    main()
