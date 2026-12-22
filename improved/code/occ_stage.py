"""Occupational stage of the BLS employment projections, written from the Handbook of Methods,
"Employment Projections: Calculation" (last modified August 29, 2024), sections "Projected wage and
salary employment" and "Factors affecting demand for occupations".

Wage and salary employment of occupation o in industry i in the projected year =
projected employment of industry i  x  projected share of o in i.
Projected share = base-year share x change factor (the analysts' numerical estimate), then the shares
of each industry are rescaled so that they add up to 100 percent.
Occupation total = sum over industries + self-employed workers (projected by occupation; taken as an input).

Inputs (CSV, employment in thousands):
  cells.csv     industry, occupation, emp_base           base-year staffing cells
  industry.csv  industry, emp_base, emp_proj             industry totals, base and projected
  factors.csv   industry, occupation, factor             optional; a missing cell has no factor
  selfemp.csv   occupation, emp_base, emp_proj           optional; self-employed workers by occupation
The pseudo-occupation "_unassigned_" holds, in each industry, the employment not in any cell
(suppressed cells), so that base shares add up to 1.

Switch --rescale:
  others (default): cells without a factor (and _unassigned_) absorb the change in proportion to
                    their shares; if every cell has a factor, all shares are scaled.
  all:              every share is scaled by the same number.
"""
import argparse
import sys

import numpy as np
import pandas as pd

UNASSIGNED = "_unassigned_"


def check_factors(cells, factors):
    """Stop on factor lines that would be ignored or counted twice (added after the second check)."""
    key = ["industry", "occupation"]
    dup = factors[factors.duplicated(key)]
    if len(dup):
        raise ValueError(f"{len(dup)} repeated factor lines, first: {dup[key].iloc[0].tolist()}")
    lost = factors[~factors.set_index(key).index.isin(cells.set_index(key).index)]
    if len(lost):
        raise ValueError(f"{len(lost)} factor lines match no cell, first: {lost[key].iloc[0].tolist()}")


def project(cells, industry, factors=None, selfemp=None, rescale="others"):
    cells = cells[["industry", "occupation", "emp_base"]].copy()
    ind = industry.set_index("industry")[["emp_base", "emp_proj"]]
    missing = set(cells["industry"]) - set(ind.index)
    if missing:
        raise ValueError(f"industries with cells but no totals: {sorted(missing)[:5]}")
    # pseudo-occupation for employment in no cell
    assigned = cells.groupby("industry")["emp_base"].sum()
    un = (ind["emp_base"] - assigned.reindex(ind.index).fillna(0.0)).rename("emp_base").reset_index()
    un["occupation"] = UNASSIGNED
    cells = pd.concat([cells, un[["industry", "occupation", "emp_base"]]], ignore_index=True)
    cells["share_base"] = cells["emp_base"] / cells["industry"].map(ind["emp_base"])
    if factors is not None and len(factors):
        f = factors[["industry", "occupation", "factor"]]
        check_factors(cells, f)
        cells = cells.merge(f, on=["industry", "occupation"], how="left")
    else:
        cells["factor"] = np.nan
    has_f = cells["factor"].notna()
    cells["share_adj"] = np.where(has_f, cells["share_base"] * cells["factor"], cells["share_base"])
    out = []
    for i, g in cells.groupby("industry", sort=False):
        g = g.copy()
        hf = g["factor"].notna()
        free = g.loc[~hf, "share_adj"].sum()
        if rescale == "others" and free > 0:
            k = (1.0 - g.loc[hf, "share_adj"].sum()) / free
            if k < 0:
                raise ValueError(f"industry {i}: the shares set by factors add up to more than 1, "
                                 "so the other shares would turn negative")
            g["share_proj"] = np.where(hf, g["share_adj"], g["share_adj"] * k)
        else:
            tot = g["share_adj"].sum()
            g["share_proj"] = g["share_adj"] / tot if tot > 0 else 0.0
        out.append(g)
    cells = pd.concat(out, ignore_index=True)
    cells["emp_proj"] = cells["share_proj"] * cells["industry"].map(ind["emp_proj"])
    occ = cells[cells["occupation"] != UNASSIGNED].groupby("occupation")[["emp_base", "emp_proj"]].sum()
    occ.columns = ["ws_base", "ws_proj"]
    if selfemp is not None and len(selfemp):
        se = selfemp.set_index("occupation")[["emp_base", "emp_proj"]]
        se.columns = ["se_base", "se_proj"]
        occ = occ.join(se, how="outer").fillna(0.0)
    else:
        occ["se_base"] = 0.0
        occ["se_proj"] = 0.0
    occ["emp_base"] = occ["ws_base"] + occ["se_base"]
    occ["emp_proj"] = occ["ws_proj"] + occ["se_proj"]
    occ["change"] = occ["emp_proj"] - occ["emp_base"]
    occ["pct_change"] = 100.0 * occ["change"] / occ["emp_base"]
    return occ.reset_index(), cells


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--cells", required=True)
    p.add_argument("--industry", required=True)
    p.add_argument("--factors")
    p.add_argument("--selfemp")
    p.add_argument("--rescale", choices=["others", "all"], default="others")
    p.add_argument("--out", required=True, help="CSV of occupation totals")
    a = p.parse_args(argv)
    rd = lambda x: pd.read_csv(x, dtype={"industry": str, "occupation": str}, comment="#")
    occ, _ = project(rd(a.cells), rd(a.industry), rd(a.factors) if a.factors else None,
                     rd(a.selfemp) if a.selfemp else None, a.rescale)
    occ.to_csv(a.out, index=False)


if __name__ == "__main__":
    sys.exit(main())
