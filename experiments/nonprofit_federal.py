"""Taxpayer edge: join single-audit federal spending (fac.gov `general` table) to
Form 990 filers by EIN, then count the Result 29 patterns by federal share.

Data (not in the repository):
  https://www.irs.gov/pub/irs-soi/25eoextract990.zip
  https://app.fac.gov/dissemination/public-data/gsa/audit-year/2024-ay-general.csv
Usage: python experiments/nonprofit_federal.py 25eoextract990.zip 2024-ay-general.csv out.json
Only organization-level columns are read. Contact names in the audit file are never loaded.
"""
import json, sys, zipfile
import numpy as np, pandas as pd

COLS = ["auditee_ein", "fy_end_date", "entity_type", "total_amount_expended",
        "is_internal_control_material_weakness_disclosed"]


def main(p990, pfac, out_path, years=("2023", "2024")):
    z = zipfile.ZipFile(p990)
    with z.open(z.namelist()[0]) as f:
        df = pd.read_csv(f, low_memory=False)
    df.columns = [c.strip() for c in df.columns]
    df = df.sort_values("tax_pd").drop_duplicates("EIN", keep="last")
    num = lambda c: pd.to_numeric(df[c], errors="coerce").fillna(0)
    t = pd.DataFrame({"EIN": df.EIN, "k": pd.to_numeric(df.nonpfrea, errors="coerce").fillna(0).astype(int),
                      "E": num("totfuncexpns"), "NA": num("totnetassetend"), "mfee": num("feesforsrvcmgmt"),
                      "ins": num("compnsatncurrofcr") + num("compnsatnandothr"),
                      "grants": num("grntstogovt") + num("grnsttoindiv") + num("grntstofrgngovt")})
    fa = pd.read_csv(pfac, usecols=COLS, dtype=str)
    fa["fed"] = pd.to_numeric(fa.total_amount_expended, errors="coerce")
    fa["ein"] = pd.to_numeric(fa.auditee_ein, errors="coerce")
    fa = fa[fa.fy_end_date.str[:4].isin(years)].sort_values("fy_end_date").drop_duplicates("ein", keep="last")
    m = t.merge(fa[["ein", "fed", "is_internal_control_material_weakness_disclosed"]], left_on="EIN", right_on="ein", how="left")
    m["share"] = m.fed / m.E.where(m.E > 0)
    b = m[m.E >= 1e6].copy()
    b["A"] = b.ins / b.E >= .25
    b["B"] = b.mfee / b.E >= .25
    b["C"] = (b.NA / b.E >= 10) & (b.grants / b.E < .05) & (~b.k.isin([2, 3]))
    b["any"] = b.A | b.B | b.C
    b["weak"] = b.is_internal_control_material_weakness_disclosed.str.lower().eq("yes")
    b["grp"] = np.select([b.fed.isna(), b.share > 1, b.share >= .5, b.share >= .1],
                         ["no single audit", "share over 100%", "federal 50-100%", "federal 10-50%"], "federal under 10%")
    g = b.groupby("grp").agg(n=("E", "size"), spend_bn=("E", lambda s: s.sum() / 1e9), fed_bn=("fed", lambda s: s.sum() / 1e9),
                             A=("A", "sum"), B=("B", "sum"), C=("C", "sum"), any_n=("any", "sum"),
                             any_pct=("any", lambda s: 100 * s.mean()), weak_pct=("weak", lambda s: 100 * s.mean()))
    g["fed_to_flagged_bn"] = b[b["any"]].groupby("grp").fed.sum() / 1e9
    res = {"years": list(years), "audited_eins": len(fa), "matched_990": int(m.fed.notna().sum()),
           "matched_federal_bn": m.fed.sum() / 1e9, "groups": g.round(4).reset_index().to_dict("records")}
    json.dump(res, open(out_path, "w"), indent=1, default=float)
    print(g.round(3).to_string())


if __name__ == "__main__":
    main(*sys.argv[1:4])
