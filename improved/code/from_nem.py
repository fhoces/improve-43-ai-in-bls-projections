"""Build the inputs of occ_stage.py from the 2023-33 National Employment Matrix (matrix.xlsx).

Usage: python3 from_nem.py <matrix.xlsx> <output folder>
Writes cells.csv, industry.csv, selfemp.csv, factors_implied.csv, factors_none.csv (empty) and
nem_totals.csv (published occupation totals, TE1000, for the checks).

Choices (see out/choices.tsv):
- Industries: the "Line item" industry rows (detailed industries) plus one residual industry
  "RESID" = total wage and salary employment (TE1200) minus the sum of the detailed industries.
  Summary industries are not used: their children are not all displayed.
- Occupations: the "Line item" occupation rows (detailed occupations).
- An occupation's cell in RESID = its TE1200 value minus the sum of its displayed detailed-industry cells.
- Self-employed workers: the occupation's TE1100 row (0 when not displayed).
- RESID's _unassigned_ is negative: occupation residuals also hold employment in suppressed cells of
  detailed industries, which those industries already count as _unassigned_. It is bookkeeping that keeps
  RESID's total; it is not an occupation.
- Implied factor of a cell = (2033 cell / 2033 industry) / (2023 cell / 2023 industry), computed from
  employment levels (the percent columns are rounded to 0.1). Also for _unassigned_ in each industry.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def load(path):
    m = pd.read_excel(path, sheet_name="Matrix", dtype={"Industry code": str, "Occupation code": str})
    m = m.rename(columns={"Industry code": "industry", "Occupation code": "occupation",
                          "2023 Employment": "e23", "2033 Employment": "e33"})
    return m


def build(m):
    te = m["industry"].str.startswith("TE")
    det_ind = (m["Industry type"] == "Line item") & ~te
    det_occ = m["Occupation type"] == "Line item"
    tot_occ = m["occupation"] == "00-0000"
    # industry totals
    ind = m[det_ind & tot_occ][["industry", "e23", "e33"]].rename(columns={"e23": "emp_base", "e33": "emp_proj"})
    ws = m[(m["industry"] == "TE1200") & tot_occ].iloc[0]
    resid_ind = pd.DataFrame({"industry": ["RESID"], "emp_base": [ws["e23"] - ind["emp_base"].sum()],
                              "emp_proj": [ws["e33"] - ind["emp_proj"].sum()]})
    industry = pd.concat([ind, resid_ind], ignore_index=True)
    # cells
    c = m[det_ind & det_occ][["industry", "occupation", "e23", "e33"]]
    occ_ws = m[(m["industry"] == "TE1200") & det_occ].set_index("occupation")[["e23", "e33"]]
    sums = c.groupby("occupation")[["e23", "e33"]].sum().reindex(occ_ws.index).fillna(0.0)
    r = (occ_ws - sums).reset_index()
    r["industry"] = "RESID"
    cells_full = pd.concat([c, r[["industry", "occupation", "e23", "e33"]]], ignore_index=True)
    cells = cells_full.rename(columns={"e23": "emp_base"})[["industry", "occupation", "emp_base"]]
    # self-employed
    se = m[(m["industry"] == "TE1100") & det_occ][["occupation", "e23", "e33"]]
    se = se.rename(columns={"e23": "emp_base", "e33": "emp_proj"})
    # implied factors, cells and _unassigned_
    ib = industry.set_index("industry")
    f = cells_full.copy()
    f["factor"] = (f["e33"] / f["industry"].map(ib["emp_proj"])) / (f["e23"] / f["industry"].map(ib["emp_base"]))
    asg = cells_full.groupby("industry")[["e23", "e33"]].sum()
    un = (ib[["emp_base", "emp_proj"]].rename(columns={"emp_base": "e23", "emp_proj": "e33"}) - asg).reset_index()
    un["occupation"] = "_unassigned_"
    un["factor"] = (un["e33"] / un["industry"].map(ib["emp_proj"])) / (un["e23"] / un["industry"].map(ib["emp_base"]))
    factors = pd.concat([f, un], ignore_index=True)[["industry", "occupation", "factor"]]
    # a base of 0 gives no factor (the share cannot be scaled): left free, absorbed by rescaling
    factors = factors[np.isfinite(factors["factor"])]
    totals = m[(m["industry"] == "TE1000")][["occupation", "Occupation title", "Occupation type", "e23", "e33",
                                             "Numeric change, 2023-33", "Percent change, 2023-33"]]
    return cells, industry, se, factors, totals, un


def main(argv):
    m = load(argv[1])
    out = Path(argv[2])
    out.mkdir(parents=True, exist_ok=True)
    cells, industry, se, factors, totals, un = build(m)
    cells.to_csv(out / "cells.csv", index=False)
    industry.to_csv(out / "industry.csv", index=False)
    se.to_csv(out / "selfemp.csv", index=False)
    factors.to_csv(out / "factors_implied.csv", index=False)
    pd.DataFrame(columns=["industry", "occupation", "factor"]).to_csv(out / "factors_none.csv", index=False)
    totals.to_csv(out / "nem_totals.csv", index=False)
    un.to_csv(out / "unassigned.csv", index=False)
    print(f"cells {len(cells)}, industries {len(industry)}, self-employed rows {len(se)}, factors {len(factors)}")


if __name__ == "__main__":
    main(sys.argv)
