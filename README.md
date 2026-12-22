# Improvement of "Incorporating AI impacts in BLS employment projections: occupational case studies" (Machovec, Rieley and Rolen)

Monthly Labor Review, February 2025, https://doi.org/10.21916/mlr.2025.1.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the
Handbook of Methods the article cites, for the stage where the agency's judgment on AI enters its projections (industry employment split
into occupations by staffing patterns that analysts change), with checks against the agency's public 2023-33 matrix and tests on made-up
files. Everything is in `improved/`. It holds none of the authors' materials and no input data. The code cannot reproduce the projections:
the analysts' change factors are not public.

## Where to get the original materials

- **The article**: https://doi.org/10.21916/mlr.2025.1 (bls.gov refuses scripts; read it in a browser). The authors published no code and no data.
- **2023-33 National Employment Matrix**: https://www.bls.gov/emp/ind-occ-matrix/matrix.xlsx (that address now serves a newer cycle). The copy
  used is an Internet Archive capture of 18 June 2025; address, capture time and checksum are in `improved/inputs/SOURCES.tsv`.
- **Handbook of Methods, Employment Projections, Calculation**: https://www.bls.gov/opub/hom/emp/calculation.htm (version of 29 August 2024;
  Internet Archive capture of 26 September 2024).
- **Table 1.12, factors affecting occupational utilization, 2023-33**: https://www.bls.gov/emp/tables/factors-affecting-occupational-utilization.htm
  (Internet Archive capture of 1 January 2025).
- **The analysts' change factors**: not public. Only the agency holds them.

## Running

Python 3 with pandas, numpy and openpyxl, from `improved/`. Save the three public files in `improved/inputs/` as
`matrix-2023-33.xlsx`, `hom-emp-calculation-2024-08-29.html` and `table1-12-factors-2023-33.html`, then:

    python3 code/from_nem.py inputs/matrix-2023-33.xlsx inputs/derived
    python3 code/inventory.py inputs/matrix-2023-33.xlsx out
    python3 code/run_checks.py inputs/derived out
    python3 code/table112.py inputs/table1-12-factors-2023-33.html out
    python3 test/test_occ_stage.py
    python3 test/test_second_check.py

`improved/README.md` describes each script, the input layout for a user who has change factors to try, and the two files for all occupations.
