"""Test of occ_stage.py on made-up files (MADE UP, FOR EXECUTION ONLY). Writes only passed or failed."""
import sys
from pathlib import Path

import pandas as pd

here = Path(__file__).parent
sys.path.insert(0, str(here.parent / "code"))
from occ_stage import project, UNASSIGNED  # noqa: E402

rd = lambda n: pd.read_csv(here / "madeup" / n, dtype={"industry": str, "occupation": str}, comment="#")
cells, ind, fac, se = rd("cells.csv"), rd("industry.csv"), rd("factors.csv"), rd("selfemp.csv")
res = []


def check(name, cond):
    res.append(f"{name}: {'passed' if cond else 'failed'}")


for mode in ("others", "all"):
    occ, c = project(cells, ind, fac, se, mode)
    tot = c.groupby("industry")["emp_proj"].sum()
    proj = ind.set_index("industry")["emp_proj"]
    check(f"{mode}: every industry keeps its projected total", all(abs(tot[i] - proj[i]) < 1e-9 for i in proj.index))
    a = c.set_index(["industry", "occupation"])
    check(f"{mode}: shares of every industry add up to 1", all(abs(g["share_proj"].sum() - 1) < 1e-12 for _, g in c.groupby("industry")))
    check(f"{mode}: the planted factor lowers its share", a.loc[("A", "o2"), "share_proj"] < a.loc[("A", "o2"), "share_base"])
    check(f"{mode}: industries with no factor keep base shares",
          all(abs(r.share_proj - r.share_base) < 1e-12 for r in c[c.industry != "A"].itertuples()))
    check(f"{mode}: self-employment is added to the occupation total",
          abs(occ.set_index("occupation").loc["o3", "emp_proj"] - occ.set_index("occupation").loc["o3", "ws_proj"] - 5) < 1e-12)
    check(f"{mode}: no row for the pseudo-occupation in the totals", UNASSIGNED not in set(occ["occupation"]))
occ_o, c_o = project(cells, ind, fac, se, "others")
a = c_o.set_index(["industry", "occupation"])
check("others: the planted cell keeps exactly base share times factor",
      abs(a.loc[("A", "o2"), "share_proj"] - a.loc[("A", "o2"), "share_base"] * 0.5) < 1e-12)
occ_a, c_a = project(cells, ind, fac, se, "all")
b = c_a.set_index(["industry", "occupation"])
check("all: the planted cell ends above base share times factor (it is scaled too)",
      b.loc[("A", "o2"), "share_proj"] > b.loc[("A", "o2"), "share_base"] * 0.5)
occ_n, c_n = project(cells, ind, None, se, "others")
check("no factors: every cell grows with its industry",
      all(abs(r.emp_proj - r.emp_base * ind.set_index("industry").loc[r.industry, "emp_proj"] /
              ind.set_index("industry").loc[r.industry, "emp_base"]) < 1e-9 for r in c_n.itertuples()))
(here / "RESULT.txt").write_text("Test of occ_stage.py on made-up files (MADE UP, FOR EXECUTION ONLY)\n" + "\n".join(res) + "\n")
print("\n".join(res))
sys.exit(0 if all(r.endswith("passed") for r in res) else 1)
