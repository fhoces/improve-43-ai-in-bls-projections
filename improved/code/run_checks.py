"""Checks of the occupational-stage code against the 2023-33 National Employment Matrix and the article.

Usage: python3 run_checks.py <derived folder> <out folder>
Writes out/checks.txt, out/vintage.csv, out/identity.csv, out/fixed_shares.csv.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from occ_stage import project  # noqa: E402

# Article values: code, title, 2023, 2033, numeric change, percent change, place in the article
ARTICLE = [
    ("00-0000", "Total, all occupations", 167849.8, 174589.0, 6739.2, 4.0, "Table 1"),
    ("15-1200", "Computer occupations", 5021.8, 5608.5, 586.8, 11.7, "Table 1"),
    ("15-1242", "Database administrators", 80.5, 87.1, 6.6, 8.2, "Table 1"),
    ("15-1243", "Database architects", 61.4, 68.0, 6.6, 10.8, "Table 1"),
    ("15-1252", "Software developers", 1692.1, 1995.7, 303.7, 17.9, "Table 1"),
    ("23-0000", "Legal occupations", 1394.4, 1446.2, 51.8, 3.7, "Table 2"),
    ("23-1011", "Lawyers", 859.0, 903.3, 44.2, 5.2, "Table 2"),
    ("23-2011", "Paralegals and legal assistants", 366.2, 370.5, 4.3, 1.2, "Table 2"),
    ("13-0000", "Business and financial operations occupations", 10977.2, 11738.5, 761.3, 6.9, "Table 3"),
    ("13-1031", "Claims adjusters, examiners, and investigators", 345.2, 330.0, -15.2, -4.4, "Table 3"),
    ("13-1032", "Insurance appraisers, auto damage", 10.5, 9.5, -1.0, -9.2, "Table 3"),
    ("13-2031", "Budget analysts", 50.8, 52.7, 2.0, 3.9, "Table 3"),
    ("13-2041", "Credit analysts", 73.7, 70.8, -2.8, -3.9, "Table 3"),
    ("13-2051", "Financial and investment analysts", 347.4, 380.5, 33.1, 9.5, "Table 3"),
    ("13-2052", "Personal financial advisors", 321.0, 375.9, 55.0, 17.1, "Table 3"),
    ("17-0000", "Architecture and engineering occupations", 2639.7, 2819.7, 180.0, 6.8, "Table 4"),
    ("17-2011", "Aerospace engineers", 68.9, 73.0, 4.1, 6.0, "Table 4"),
    ("17-2051", "Civil engineers", 341.8, 363.9, 22.1, 6.5, "Table 4"),
    ("17-2071", "Electrical engineers", 189.1, 206.3, 17.2, 9.1, "Table 4"),
    ("17-2072", "Electronics engineers, except computer", 98.7, 107.6, 8.9, 9.1, "Table 4"),
    ("17-3021", "Aerospace engineering and operations technologists and technicians", 11.0, 11.9, 0.9, 7.9, "Table 4"),
    ("17-3023", "Electrical and electronic engineering technologists and technicians", 99.6, 102.6, 3.0, 3.0, "Table 4"),
]
CONCLUSION = [("31-9094", "Medical transcriptionists", -4.7, "Conclusion"), ("43-4051", "Customer service representatives", -5.0, "Conclusion")]
GROUP_PREFIX = {"00-0000": "", "15-1200": "15-12", "23-0000": "23-", "13-0000": "13-", "17-0000": "17-"}


def rd(p):
    return pd.read_csv(p, dtype={"industry": str, "occupation": str})


def with_groups(occ):
    occ = occ.set_index("occupation")
    rows = {}
    for g, pre in GROUP_PREFIX.items():
        sel = occ[occ.index.str.startswith(pre)] if pre else occ
        rows[g] = sel[["emp_base", "emp_proj"]].sum()
    gdf = pd.DataFrame(rows).T
    out = pd.concat([occ[["emp_base", "emp_proj"]], gdf])
    out["pct_change"] = 100 * (out["emp_proj"] / out["emp_base"] - 1)
    return out


def main(argv):
    d, out = Path(argv[1]), Path(argv[2])
    nem = rd(d / "nem_totals.csv").set_index("occupation")
    lines = []
    # 1. vintage
    v = []
    for code, title, e23, e33, ch, pct, ln in ARTICLE:
        r = nem.loc[code]
        ok = (round(r["e23"], 1) == e23 and round(r["e33"], 1) == e33 and round(r["Numeric change, 2023-33"], 1) == ch
              and round(r["Percent change, 2023-33"], 1) == pct)
        v.append((code, title, e23, r["e23"], e33, r["e33"], ch, r["Numeric change, 2023-33"], pct,
                  r["Percent change, 2023-33"], "match" if ok else "MISS"))
    for code, title, pct, ln in CONCLUSION:
        r = nem.loc[code]
        ok = round(r["Percent change, 2023-33"], 1) == pct
        v.append((code, title, None, r["e23"], None, r["e33"], None, r["Numeric change, 2023-33"], pct,
                  r["Percent change, 2023-33"], "match" if ok else "MISS"))
    vdf = pd.DataFrame(v, columns=["code", "title", "article_2023", "nem_2023", "article_2033", "nem_2033",
                                   "article_change", "nem_change", "article_pct", "nem_pct", "verdict"])
    vdf.to_csv(out / "vintage.csv", index=False)
    lines.append("1. Vintage check: article Tables 1 to 4 (22 rows) and the conclusion's two percents against the")
    lines.append("   matrix's total rows (TE1000). Rule: levels and change equal to 0.1 thousand, percent equal to the printed digit.")
    for r in vdf.itertuples():
        lines.append(f"   {r.code} {r.title[:45]:45s} 2023 {r.article_2023} / {r.nem_2023}; 2033 {r.article_2033} / {r.nem_2033}; "
                     f"pct {r.article_pct} / {r.nem_pct}: {r.verdict}")
    lines.append(f"   Result: {(vdf.verdict == 'match').sum()} of {len(vdf)} match.")

    cells, ind, se = rd(d / "cells.csv"), rd(d / "industry.csv"), rd(d / "selfemp.csv")
    # 2. identity
    occ_id, _ = project(cells, ind, rd(d / "factors_implied.csv"), se, "others")
    g = with_groups(occ_id)
    codes = [a[0] for a in ARTICLE] + [c[0] for c in CONCLUSION]
    idt = pd.DataFrame({"code": codes, "code_2033": [g.loc[c, "emp_proj"] for c in codes],
                        "nem_2033": [nem.loc[c, "e33"] for c in codes],
                        "code_2023": [g.loc[c, "emp_base"] for c in codes], "nem_2023": [nem.loc[c, "e23"] for c in codes]})
    idt["diff_2033"] = idt["code_2033"] - idt["nem_2033"]
    idt["diff_2023"] = idt["code_2023"] - idt["nem_2023"]
    idt.to_csv(out / "identity.csv", index=False)
    det = occ_id.set_index("occupation").join(nem[["e23", "e33"]], how="inner")
    det = det[~det.index.isin(GROUP_PREFIX)]
    lines.append("")
    lines.append("2. Identity check: the code with the implied change factors returns the matrix's 2033 totals.")
    lines.append("   Rule set before the work (the verdict): 0.1 thousand for every row, groups included.")
    lines.append("   Second rule (set after the first run, an explanation only, reasons in out/choices.tsv): 0.2 thousand for detailed")
    lines.append("   occupations, 0.5 for groups, 3.0 for the all-occupations total. The published total row (TE1000)")
    lines.append("   is itself rounded and equals self-employed (TE1100) plus wage and salary (TE1200) only to 0.1;")
    lines.append("   one industry (112000) has no unassigned employment in 2023 and 0.4 thousand in 2033, which no")
    lines.append("   factor can reproduce; 205 occupations have no self-employed row (1.4 thousand in all).")
    for r in idt.itertuples():
        t1 = 0.1
        t2 = 3.0 if r.code == "00-0000" else (0.5 if r.code in GROUP_PREFIX else 0.2)
        ok1 = abs(r.diff_2033) <= t1 + 1e-9 and abs(r.diff_2023) <= t1 + 1e-9
        ok2 = abs(r.diff_2033) <= t2 + 1e-9 and abs(r.diff_2023) <= t2 + 1e-9
        lines.append(f"   {r.code}: 2023 {r.code_2023:.2f} / {r.nem_2023}; 2033 {r.code_2033:.2f} / {r.nem_2033}: "
                     f"first rule {'match' if ok1 else 'MISS'}, second rule {'match' if ok2 else 'MISS'}")
    gap = idt[["diff_2033", "diff_2023"]].abs().max(axis=1)
    n1 = int((gap <= 0.1 + 1e-9).sum())
    n_wide = int((gap <= idt["code"].map(lambda c: 0.5 if c in GROUP_PREFIX else 0.1) + 1e-9).sum())
    lines.append(f"   Verdict under the rule set before the work (0.1 thousand, every row): {n1} of {len(idt)} match; {n_wide} of {len(idt)} if the group rows")
    lines.append("   are allowed 0.5 (the tolerance first coded, which was wrong). The check")
    lines.append("   fell short and is reported as it is, nothing tuned. The second rule is an explanation of the misses, not the verdict.")
    lines.append(f"   All {len(det)} detailed occupations: largest absolute gap 2023 {abs(det.emp_base - det.e23).max():.2f}, "
                 f"2033 {abs(det.emp_proj - det.e33).max():.2f} thousand.")
    n_det = int((((det.emp_base - det.e23).abs() > 0.1 + 1e-9) | ((det.emp_proj - det.e33).abs() > 0.1 + 1e-9)).sum())
    lines.append(f"   Detailed occupations more than 0.1 thousand off in either year: {n_det} of {len(det)}.")
    # 3. fixed shares
    occ_fx, _ = project(cells, ind, None, se, "others")
    gf = with_groups(occ_fx)
    resid = cells[cells.industry == "RESID"].set_index("occupation")["emp_base"]
    ws = cells.groupby("occupation")["emp_base"].sum()
    fx = pd.DataFrame({"code": codes,
                       "title": [a[1] for a in ARTICLE] + [c[1] for c in CONCLUSION],
                       "emp_2023": [nem.loc[c, "e23"] for c in codes],
                       "published_2033": [nem.loc[c, "e33"] for c in codes],
                       "fixed_shares_2033": [gf.loc[c, "emp_proj"] for c in codes]})
    # published percent: the matrix's own column (computed by the agency from unrounded levels)
    fx["published_pct"] = [nem.loc[c, "Percent change, 2023-33"] for c in codes]
    fx["fixed_shares_pct"] = [100 * (gf.loc[c, "emp_proj"] / gf.loc[c, "emp_base"] - 1) for c in codes]
    fx["staffing_change_pts"] = fx.published_pct - fx.fixed_shares_pct
    fx["resid_share_2023"] = [resid.get(c, float("nan")) / ws.get(c, float("nan")) if c not in GROUP_PREFIX else float("nan")
                              for c in codes]
    fx.round(3).to_csv(out / "fixed_shares.csv", index=False)
    lines.append("")
    lines.append("3. Diagnostic (not a match, not an effect of AI): 2033 employment with 2023 staffing shares held fixed")
    lines.append("   in every industry, the matrix's 2033 industry totals, self-employed as published. The gap to the")
    lines.append("   published percent is the change in staffing patterns from all causes in the agency's projection.")
    rb = ind.set_index("industry").loc["RESID"]
    wsb = ind["emp_base"].sum()
    lines.append(f"   Published percent: the matrix's own column. The residual industry RESID holds {rb.emp_base:,.1f} of")
    lines.append(f"   {wsb:,.1f} thousand wage and salary jobs in 2023 ({100 * rb.emp_base / wsb:.0f} percent) and grows at one blended rate;")
    lines.append("   levels are rounded to 0.1 thousand. Gaps under about one point are noise where the residual share")
    lines.append("   is near 0.1 or the occupation is small.")
    for r in fx.itertuples():
        lines.append(f"   {r.code} {r.title[:45]:45s} published {r.published_pct:6.1f}%  fixed shares {r.fixed_shares_pct:6.1f}%  "
                     f"staffing {r.staffing_change_pts:+6.1f} pts  (residual share {r.resid_share_2023:.2f})")
    (out / "checks.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv)
