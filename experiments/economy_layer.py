"""Result 25: the US economy as a flow graph at industry level. A first descriptive map, not a verdict.

Data. The 2017 detailed use table of the Bureau of Economic Analysis (producer prices, after redefinitions,
about 400 industries), read from the Environmental Protection Agency's public repository `USEPA/useeior`
(MIT licence; the underlying tables are US government work). Amounts are millions of 2017 dollars. Kept
outside this repository in data/econ/bea.

What is computed, written before the run after reading only the table's layout:

  kept        gross operating surplus as a share of the industry's output. Surplus is what is left after paying
              suppliers, workers and taxes on production: profit, interest, rent and the wearing out of capital.
  reliance    how much output in the rest of the economy disappears if the industry is removed, per dollar of
              its own output. This is the standard hypothetical-extraction calculation on the input-output
              table: the industry's purchases and its sales to other industries are both taken out.
  kept per reliance   surplus divided by the output elsewhere that relies on the industry.

What it is not. This is input-output accounting that economists have done for decades; nothing here is a new
method. A high share kept is not evidence of rent. Three known reasons an industry keeps a lot, stated before
looking: it uses a lot of capital (surplus includes the cost of that capital, and this table has no capital
stock to set it against); it is an accounting construct (owner-occupied housing is all imputed rent with no
workers); or it holds real market power. The table cannot tell these apart. Bypass and captivity, the other
two readings of curryswarm/flowgraph.py, are not defined at this level because the table shows no alternatives.

Run: python3 experiments/economy_layer.py
"""
import json, os, sys

BEA = "/home/claude/data/econ/bea/"


def load():
    import pyreadr
    use = list(pyreadr.read_r(BEA + "Detail_Use_2017_PRO_AfterRedef_17sch.rda").values())[0].fillna(0.0)
    names = list(pyreadr.read_r(BEA + "Detail_IndustryCodeName_2017.rda").values())[0]
    names = dict(zip(names.iloc[:, 0], names.iloc[:, 1]))
    return use, names


def main(out_path="results/economy_layer_v0.27.json", min_output=20000.0):
    import numpy as np
    use, names = load()
    inds = [c for c in use.columns if c in use.index and c in names]          # industries that also appear as commodities
    z = use.loc[inds, inds].to_numpy(float)
    comp, tax, gos = (use.loc[r, inds].to_numpy(float) for r in ("V00100", "V00200", "V00300"))
    x = use.loc["T008", inds].to_numpy(float) if "T008" in use.index else z.sum(0) + comp + tax + gos
    ok = x > 0
    a = np.zeros_like(z)
    a[:, ok] = z[:, ok] / x[ok]
    n = len(inds)
    final = x - z.sum(1)                                                       # what each industry sells outside the table of industries
    base = np.linalg.solve(np.eye(n) - a, final)
    rows = []
    for j in range(n):
        if x[j] < min_output:
            continue
        a2 = a.copy()
        a2[j, :] = 0.0
        a2[:, j] = 0.0
        f2 = final.copy()
        f2[j] = 0.0
        without = np.linalg.solve(np.eye(n) - a2, f2)
        lost_elsewhere = float(np.delete(base - without, j).sum())
        rows.append({"code": inds[j], "industry": names[inds[j]], "output": float(x[j]), "surplus": float(gos[j]),
                     "workers": float(comp[j]), "kept": float(gos[j] / x[j]), "paid_to_workers": float(comp[j] / x[j]),
                     "reliance": lost_elsewhere / float(x[j]), "kept_per_reliance": float(gos[j]) / lost_elsewhere if lost_elsewhere > 0 else None})
    total_x, total_gos = float(x.sum()), float(gos.sum())
    res = {"year": 2017, "industries_in_table": n, "industries_with_output_of_20_billion_or_more": len(rows),
           "total_output_millions": total_x, "total_surplus_millions": total_gos, "surplus_share_of_output": total_gos / total_x,
           "check_leontief_reproduces_output": float(np.max(np.abs(base - x) / np.maximum(x, 1.0))), "rows": rows}
    print(f"{n} industries; {len(rows)} with output of $20 billion or more; total output ${total_x/1e6:.1f} trillion; surplus is {total_gos/total_x:.1%} of output")
    print("check, largest relative gap between the model's output and the table's:", round(res["check_leontief_reproduces_output"], 4))
    med = lambda k: sorted(r[k] for r in rows)[len(rows) // 2]
    print(f"median share kept {med('kept'):.1%}; median reliance {med('reliance'):.2f}")

    def show(title, key, top=15, reverse=True):
        print("\n" + title)
        for r in sorted([r for r in rows if r[key] is not None], key=lambda r: r[key], reverse=reverse)[:top]:
            print(f"  {r['industry'][:58]:58s} output ${r['output']/1000:7.0f}bn  surplus ${r['surplus']/1000:6.0f}bn  kept {r['kept']:5.1%}  workers {r['paid_to_workers']:5.1%}  reliance {r['reliance']:.2f}  kept/reliance {r['kept_per_reliance']:.2f}")
    show("Largest surplus in dollars", "surplus")
    show("Largest share kept", "kept")
    show("Most kept per dollar of output elsewhere that relies on it", "kept_per_reliance")
    show("Least kept per dollar of reliance", "kept_per_reliance", reverse=False)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    json.dump(res, open(out_path, "w"), indent=1)
    return res


if __name__ == "__main__":
    main()
