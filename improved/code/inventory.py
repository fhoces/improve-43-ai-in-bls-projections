"""Inventory of the matrix workbook: sheets, columns, row types, total rows, how line items and summaries nest.

Usage: python3 inventory.py <matrix.xlsx> <out folder>      Writes inventory.txt.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from from_nem import load  # noqa: E402


def main(argv):
    m = load(argv[1])
    L = [f"Sheets: {', '.join(pd.ExcelFile(argv[1]).sheet_names)}", f"Sheet Matrix: {len(m):,} rows, {m.shape[1]} columns",
         f"Repeated industry-occupation pairs: {m.duplicated(['industry', 'occupation']).sum()}; rows with no 2023 or 2033 value: "
         f"{m[['e23', 'e33']].isna().any(axis=1).sum()}", "Rows by industry type and occupation type:"]
    for (i, o), n in m.groupby(["Industry type", "Occupation type"]).size().items():
        L.append(f"  industry {i}, occupation {o}: {n:,}")
    line = m["Occupation type"] == "Line item"
    for c in ("TE1000", "TE1100", "TE1200"):
        t = m[m["industry"] == c]
        L.append(f"{c} ({t['Industry title'].iloc[0]}): {len(t):,} rows, {(t['Occupation type'] == 'Line item').sum()} detailed occupations")
    ind = m[~m["industry"].str.startswith("TE") & (m["Industry type"] == "Line item")]
    tot = ind[ind["occupation"] == "00-0000"]
    ws = m[(m["industry"] == "TE1200")].set_index("occupation")
    L.append(f"Detailed (Line item) industries: {len(tot)}. Their totals add up to {tot['e23'].sum():,.1f} thousand in 2023, "
             f"against {ws.loc['00-0000', 'e23']:,.1f} in TE1200.")
    s = ind[line.reindex(ind.index)].groupby("occupation")["e23"].sum()
    L.append(f"Software developers (15-1252), 2023: detailed industries shown add up to {s['15-1252']:,.1f}, TE1200 is "
             f"{ws.loc['15-1252', 'e23']:,.1f}. The rest is in cells the agency does not show (notes 1 and 2 of the sheet Field Descriptions).")
    L.append("The workbook marks rows only as Line item or Summary. It gives no level, so the tree of industries cannot be read from it.")
    (Path(argv[2]) / "inventory.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv)
