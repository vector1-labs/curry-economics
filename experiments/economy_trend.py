"""Result 26: the industry map over 2017 to 2023, and reliance with households counted.

Follows Result 25. Data: the Bureau of Economic Analysis summary use tables (71 industries, producer prices,
after redefinitions) for 2017 to 2023, from the public `USEPA/useeior` repository, in data/econ/bea.

Written before the run:

  Persistence. The share kept (gross operating surplus over output) for each industry in each of the seven
  years; its median, lowest and highest value, and the change from 2017 to 2023. An industry that keeps a
  large share every year is a steadier lead than one good year.

  Reliance, two ways. Open: output lost in other industries when the industry is removed (as in Result 25).
  With households: the same, with wages treated as flowing to households and households respending them
  across industries in the pattern of personal consumption, at the national ratio of consumption to all
  value added. This counts the money an industry sends back into circulation through its workers. It still
  does not measure what its customers think the product is worth; nothing in these tables can.

Capital is still not set against surplus (no capital stock in this source), so capital-heavy industries
still lead. That correction needs the fixed-assets tables and is the next step.

Run: python3 experiments/economy_trend.py
"""
import json, os, sys

BEA = "/home/claude/data/econ/bea/"
YEARS = range(2017, 2024)


def read(name):
    import pyreadr
    return list(pyreadr.read_r(BEA + name + ".rda").values())[0]


def one_year(year, names, va_codes, pce):
    import numpy as np
    use = read(f"Summary_Use_{year}_PRO_AfterRedef_17sch").fillna(0.0)
    inds = [c for c in use.columns if c in use.index and c in names]
    z = use.loc[inds, inds].to_numpy(float)
    comp, tax, gos = (use.loc[r, inds].to_numpy(float) for r in va_codes)
    x = z.sum(0) + comp + tax + gos
    n = len(inds)
    a = z / np.where(x > 0, x, 1.0)
    final = x - z.sum(1)
    gdp = float((comp + tax + gos).sum())
    spend = use.loc[inds, pce].to_numpy(float) / gdp                         # household spending per unit of income
    big = np.zeros((n + 1, n + 1))
    big[:n, :n] = a
    big[n, :n] = comp / np.where(x > 0, x, 1.0)                              # wages paid per unit of output
    big[:n, n] = spend
    wages = float(comp.sum())
    final_closed = np.append(final - spend * wages, 0.0)
    base_closed = np.linalg.solve(np.eye(n + 1) - big, final_closed)
    check = float(np.max(np.abs(base_closed[:n] - x) / np.maximum(x, 1.0)))
    out = {}
    for j in range(n):
        a2 = a.copy(); a2[j, :] = 0.0; a2[:, j] = 0.0
        f2 = final.copy(); f2[j] = 0.0
        lost_open = float(np.delete(x - np.linalg.solve(np.eye(n) - a2, f2), j).sum())
        b2 = big.copy(); b2[j, :] = 0.0; b2[:, j] = 0.0
        g2 = final_closed.copy(); g2[j] = 0.0
        sol = np.linalg.solve(np.eye(n + 1) - b2, g2)
        lost_closed = float(np.delete(x - sol[:n], j).sum())
        out[inds[j]] = {"output": float(x[j]), "surplus": float(gos[j]), "kept": float(gos[j] / x[j]) if x[j] > 0 else 0.0,
                        "paid_to_workers": float(comp[j] / x[j]) if x[j] > 0 else 0.0,
                        "reliance_open": lost_open / float(x[j]) if x[j] > 0 else 0.0,
                        "reliance_with_households": lost_closed / float(x[j]) if x[j] > 0 else 0.0}
    return out, check, float(x.sum()), float(gos.sum())


def main(out_path="results/economy_trend_v0.28.json"):
    names = read("Summary_IndustryCodeName_2017")
    names = dict(zip(names.iloc[:, 0], names.iloc[:, 1]))
    va = list(read("Summary_ValueAddedCodeName_2017").iloc[:, 0])
    fd = read("Summary_FinalDemandCodeName_2017")
    pce = [c for c, nm in zip(fd.iloc[:, 0], fd.iloc[:, 1]) if "ersonal consumption" in nm][0]
    years, totals = {}, {}
    for y in YEARS:
        years[y], check, tx, tg = one_year(y, names, va, pce)
        totals[y] = {"output_millions": tx, "surplus_share": tg / tx, "check": check}
        print(f"{y}: output ${tx/1e6:.1f} trillion, surplus {tg/tx:.1%} of output, model check {check:.4f}")
    rows = []
    for code in years[2023]:
        ks = [years[y][code]["kept"] for y in YEARS if code in years[y]]
        r = years[2023][code]
        rows.append({"code": code, "industry": names[code], "output_2023": r["output"], "surplus_2023": r["surplus"],
                     "kept_median": sorted(ks)[len(ks) // 2], "kept_min": min(ks), "kept_max": max(ks), "kept_2017": ks[0], "kept_2023": ks[-1],
                     "paid_to_workers_2023": r["paid_to_workers"], "reliance_open_2023": r["reliance_open"],
                     "reliance_with_households_2023": r["reliance_with_households"]})
    med = sorted(r["kept_median"] for r in rows)[len(rows) // 2]
    always = [r for r in rows if r["kept_min"] > 1.5 * med]
    print(f"\n{len(rows)} industries; median share kept {med:.1%}; {len(always)} kept more than 1.5 times the median in every year")

    def line(r):
        return (f"  {r['industry'][:52]:52s} output ${r['output_2023']/1000:6.0f}bn  kept median {r['kept_median']:5.1%} (low {r['kept_min']:5.1%}, high {r['kept_max']:5.1%})"
                f"  2017 {r['kept_2017']:5.1%} -> 2023 {r['kept_2023']:5.1%}  workers {r['paid_to_workers_2023']:5.1%}  reliance {r['reliance_open_2023']:.2f} / {r['reliance_with_households_2023']:.2f}")
    print("\nHighest median share kept, 2017 to 2023 (reliance: open / with households)")
    for r in sorted(rows, key=lambda r: -r["kept_median"])[:15]:
        print(line(r))
    print("\nLargest rise in share kept, 2017 to 2023")
    for r in sorted(rows, key=lambda r: -(r["kept_2023"] - r["kept_2017"]))[:8]:
        print(line(r))
    print("\nLargest fall in share kept, 2017 to 2023")
    for r in sorted(rows, key=lambda r: (r["kept_2023"] - r["kept_2017"]))[:8]:
        print(line(r))
    print("\nLowest reliance with households counted, 2023")
    for r in sorted(rows, key=lambda r: r["reliance_with_households_2023"])[:8]:
        print(line(r))
    o = sorted(rows, key=lambda r: r["reliance_open_2023"]); c = sorted(rows, key=lambda r: r["reliance_with_households_2023"])
    ro = {r["code"]: i for i, r in enumerate(o)}; rc = {r["code"]: i for i, r in enumerate(c)}
    n = len(rows)
    rho = 1 - 6 * sum((ro[k] - rc[k]) ** 2 for k in ro) / (n * (n * n - 1))
    print(f"\nRank agreement between the two reliance readings (Spearman): {rho:.2f}")
    res = {"totals": totals, "median_kept": med, "industries": n, "kept_above_1_5_times_median_every_year": [r["industry"] for r in always],
           "spearman_open_vs_households": rho, "rows": rows}
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    json.dump(res, open(out_path, "w"), indent=1)
    return res


if __name__ == "__main__":
    main()
