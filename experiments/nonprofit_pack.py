"""Nonprofit pack: readings from the IRS Form 990 annual extract (returns filed in 2025).

Data (not in the repository): https://www.irs.gov/pub/irs-soi/25eoextract990.zip
Usage: python experiments/nonprofit_pack.py /path/to/25eoextract990.zip out.json

The extract has no program / management / fundraising split and no government
grants line, so the planned "share not reaching programs" and "taxpayer
dependence" readings cannot be computed from it. What it does carry: pay of
officers and insiders, outside management fees, grants paid, net assets.
Output is counts and totals. No organization is named (the file has EINs only).
"""
import json, sys, zipfile
import pandas as pd


def main(path, out_path):
    z = zipfile.ZipFile(path)
    with z.open(z.namelist()[0]) as f:
        df = pd.read_csv(f, low_memory=False)
    df.columns = [c.strip() for c in df.columns]
    rows = len(df)
    df = df.sort_values("tax_pd").drop_duplicates("EIN", keep="last")
    num = lambda c: pd.to_numeric(df[c], errors="coerce").fillna(0)
    E, R, NA = num("totfuncexpns"), num("totrevenue"), num("totnetassetend")
    ins = num("compnsatncurrofcr") + num("compnsatnandothr")
    mfee = num("feesforsrvcmgmt")
    grants = num("grntstogovt") + num("grnsttoindiv") + num("grntstofrgngovt")
    k = pd.to_numeric(df.nonpfrea, errors="coerce").fillna(0).astype(int)
    t = pd.DataFrame({"k": k, "E": E, "R": R, "ins": ins, "mfee": mfee, "grants": grants, "NA": NA})
    big = t[t.E >= 1e6].copy()
    big["ins_sh"], big["mfee_sh"] = big.ins / big.E, big.mfee / big.E
    big["res_yrs"], big["grant_sh"] = big.NA / big.E, big.grants / big.E
    a = big.ins_sh >= .25
    b = big.mfee_sh >= .25
    c = (big.res_yrs >= 10) & (big.grant_sh < .05) & (~big.k.isin([2, 3]))
    res = {
        "rows": rows, "orgs": len(df), "revenue_bn": R.sum() / 1e9, "expenses_bn": E.sum() / 1e9,
        "net_assets_bn": NA.sum() / 1e9, "insider_pay_bn": ins.sum() / 1e9, "mgmt_fees_bn": mfee.sum() / 1e9,
        "grants_paid_bn": grants.sum() / 1e9, "n_1m_plus": len(big),
        "insider_pay_25pct": {"n": int(a.sum()), "pay_bn": big.ins[a].sum() / 1e9},
        "mgmt_fees_25pct": {"n": int(b.sum()), "fees_bn": big.mfee[b].sum() / 1e9},
        "reserves_10yrs": {"n": int(c.sum()), "net_assets_bn": big.NA[c].sum() / 1e9},
        "any": int((a | b | c).sum()),
        "by_class": big.groupby("k").agg(n=("E", "size"), expenses_bn=("E", lambda s: s.sum() / 1e9),
                                         insider_pay_med=("ins_sh", "median"),
                                         reserves_yrs_med=("res_yrs", "median")).reset_index().to_dict("records"),
    }
    json.dump(res, open(out_path, "w"), indent=1, default=float)
    print(json.dumps({x: res[x] for x in res if x != "by_class"}, indent=1, default=float))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
