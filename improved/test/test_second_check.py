"""Tests for errors found in the second check. Each fails on the first version of the code.
Made-up files only (MADE UP, FOR EXECUTION ONLY), except the last test, which reads out/. Run run_checks.py first."""
import re
import sys
from pathlib import Path

import pandas as pd

here = Path(__file__).parent
sys.path.insert(0, str(here.parent / "code"))
from occ_stage import project  # noqa: E402

rd = lambda n: pd.read_csv(here / "madeup" / n, dtype={"industry": str, "occupation": str}, comment="#")
cells, ind, se = rd("cells.csv"), rd("industry.csv"), rd("selfemp.csv")
res = []


def stops(name, rows):
    try:
        project(cells, ind, pd.DataFrame(rows, columns=["industry", "occupation", "factor"]), se)
        ok = False
    except ValueError:
        ok = True
    res.append(f"{name}: {'passed' if ok else 'failed'}")


stops("a factor line that matches no cell stops the run", [("A", "no_such_occupation", 0.5)])
stops("a repeated factor line stops the run", [("A", "o1", 0.5), ("A", "o1", 0.9)])
stops("factors that push an industry's shares above 1 stop the run", [("A", "o1", 50.0)])
d = pd.read_csv(here.parent / "out" / "identity.csv")
n = int(((d["diff_2033"].abs() <= 0.1 + 1e-9) & (d["diff_2023"].abs() <= 0.1 + 1e-9)).sum())
said = re.search(r"Verdict under the rule set before the work[^:]*: (\d+) of", (here.parent / "out" / "checks.txt").read_text())
res.append(f"the identity verdict counts every row at 0.1 thousand: {'passed' if said and int(said.group(1)) == n else 'failed'}")
(here / "RESULT-second-check.txt").write_text("Tests of the errors found in the second check\n" + "\n".join(res) + "\n")
print("\n".join(res))
sys.exit(0 if all(r.endswith("passed") for r in res) else 1)
