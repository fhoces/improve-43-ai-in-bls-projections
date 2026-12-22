# Occupational stage of the BLS employment projections, written from the published method

Study: Christine Machovec, Michael J. Rieley and Emily Rolen, "Incorporating AI impacts in BLS employment
projections: occupational case studies", Monthly Labor Review, February 2025, https://doi.org/10.21916/mlr.2025.1.
Its main output is Tables 1 to 4: 2023 and projected 2033 employment of 17 case-study occupations from the agency's
2023-33 National Employment Matrix. The authors published no code. The report is [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md). This folder adds code for the stage where the
agency's judgment on AI enters the projections: industry employment split into occupations by staffing patterns that
analysts change. It is written from the Handbook of Methods page the article cites (note 4).

What this code cannot do: run the projection from data. The analysts' change factors (where every AI adjustment
lives) are judgment the agency does not publish, and the projected industry employment comes from a licensed macro
model. Runs on the agency's published matrix are checks of the code, not a reproduction of the agency's judgment.

## Scripts (code/)

- `occ_stage.py`: the occupational stage. Projected cell = projected industry employment x projected share; projected
  share = base share x change factor, then each industry's shares rescaled to add up to 1; occupation total = sum
  over industries + self-employed. A pseudo-occupation `_unassigned_` holds employment in no displayed cell.
  Switch `--rescale others` (default: cells without a factor absorb the change) or `--rescale all`.
  It stops when a factor line matches no cell or is repeated, and when factors push an industry's shares above 1.
  Run: `python3 code/occ_stage.py --cells C --industry I [--factors F] [--selfemp S] [--rescale others|all] --out O`.
- `from_nem.py`: builds the inputs of `occ_stage.py` from the matrix workbook: `cells.csv`, `industry.csv`,
  `selfemp.csv`, `factors_implied.csv` (2033 share over 2023 share per cell), `factors_none.csv`, `nem_totals.csv`,
  `unassigned.csv`. Run: `python3 code/from_nem.py inputs/matrix-2023-33.xlsx inputs/derived`.
- `inventory.py`: sheets, columns and row types of the workbook. Run:
  `python3 code/inventory.py inputs/matrix-2023-33.xlsx out`.
- `run_checks.py`: vintage check (article tables against the matrix), identity check (code with implied factors
  against the matrix totals), and the fixed-share diagnostic. Run: `python3 code/run_checks.py inputs/derived out`.
- `table112.py`: the rows of the agency's Table 1.12 (factors affecting occupational utilization, 2023-33) as a TSV, and
  the rows of the case-study occupations with a flag for factors that name AI. Run:
  `python3 code/table112.py inputs/table1-12-factors-2023-33.html out`.
- `test/test_occ_stage.py`: the rescaling rule on made-up files (header "MADE UP, FOR EXECUTION ONLY"); writes
  passed or failed to `test/RESULT.txt`.
- `test/test_second_check.py`: tests of the errors found in the second check; run after
  `run_checks.py`. Writes `test/RESULT-second-check.txt`.

The two files for all occupations (`out/occupations_implied_factors.csv` and `out/occupations_fixed_shares.csv`) come from `occ_stage.py` itself.
They are not kept in this repository; these commands write them:

```
D=inputs/derived
for p in implied:implied_factors none:fixed_shares; do
  python3 code/occ_stage.py --cells $D/cells.csv --industry $D/industry.csv --selfemp $D/selfemp.csv \
    --factors $D/factors_${p%%:*}.csv --out out/occupations_${p##*:}.csv
done
```

Order: `from_nem.py`, then `run_checks.py`, then the two tests. Python 3 with pandas, numpy and openpyxl.

## Input layout (CSV, employment in thousands)

- cells: `industry, occupation, emp_base`
- industry: `industry, emp_base, emp_proj`
- factors: `industry, occupation, factor` (a cell with no line has no factor)
- selfemp: `occupation, emp_base, emp_proj`

## Inputs and how to get them

- `inputs/matrix-2023-33.xlsx`: the BLS 2023-33 National Employment Matrix, public. Posted at
  https://www.bls.gov/emp/ind-occ-matrix/matrix.xlsx while that cycle was current; older cycles are in the projections
  archive, https://www.bls.gov/emp/data/projections-archive.htm. bls.gov refused this script, so the copy used is
  an Internet Archive capture (address, capture time and sha256 in `inputs/SOURCES.tsv`).
- `inputs/hom-emp-calculation-2024-08-29.html`: Handbook of Methods, "Employment Projections: Calculation", last
  modified August 29, 2024, public (https://www.bls.gov/opub/hom/emp/calculation.htm); Internet Archive capture.
- `inputs/table1-12-factors-2023-33.html`: EP Table 1.12, "Factors affecting occupational utilization, projected
  2023-33", public (https://www.bls.gov/emp/tables/factors-affecting-occupational-utilization.htm while that cycle was
  current); Internet Archive capture of 2025-01-01. It gives the direction and reason of share changes, never a size.
- The analysts' change factors and the industry projections before the occupational stage: the agency's own, not
  published as inputs. Only the agency can supply them.

## Outputs (out/)

- `inventory.txt`: what the workbook holds.
- `checks.txt`: every check with its pair of numbers. `vintage.csv`, `identity.csv`, `fixed_shares.csv`: the tables.
- `table1-12.tsv`, `table1-12-case-rows.tsv`: Table 1.12 as rows; the case-study occupations' rows. Written by `table112.py`, not kept here.
- `choices.tsv`: every choice the article and the Handbook do not settle.

The fixed-share diagnostic holds every industry's 2023 staffing shares and uses the matrix's 2033 industry totals.
Its gap to the published change is the change in staffing patterns from all causes in the agency's projection. It is
not an effect of AI: the article prints no AI-only number, and the change factors bundle every reason.
