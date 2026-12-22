# Improvement report: Incorporating AI impacts in BLS employment projections: occupational case studies

| | |
|---|---|
| Study | Incorporating AI impacts in BLS employment projections: occupational case studies |
| Authors | Christine Machovec, Michael J. Rieley and Emily Rolen, 2025 |
| Version used | Monthly Labor Review, February 2025, https://doi.org/10.21916/mlr.2025.1 (page numbers below are those of a PDF print of the web article) |
| Census score before | 3 of 7: method described in detail; no code or data published |
| Census score after | 4 of 7: code written by the census project for one stage of the method, which cannot be run from the agency's inputs; mark "our code" |
| Date | 18 December 2026 (searches, code, checks); 21 December 2026 (second check, two fixes, this report) |
| Done by | Claude Opus 5.5 (searches, plan, code and checks) and Claude Opus 5.6 (second check, fixes, report), under the census project's improvement protocol |
| Cost | 12.00 dollars at API list prices: 10.67 for the plan, code and checks of 18 December and 1.33 for the second check |

## 1. Summary
The article explains how the Bureau of Labor Statistics (BLS) brings AI into its ten-year employment projections, with 17
occupations as cases, and it publishes no code. This work adds Python code for the stage where the agency's judgment on
AI enters: splitting each industry's projected jobs into occupations. That moves the study from 3 to 4 of 7: code
now exists, but the agency's own adjustments are not public, so the projections cannot be reproduced.

## 2. What the authors published
The article only. Its numbers come from the agency's regular release, the 2023-33 National Employment Matrix. That
release is public, but it holds results of the projections and was not made for the article. Places searched on 18 December 2026:

- GitHub: title searches returned nothing. A search on "national employment matrix" returned one repository, by a third
  party and on a later cycle. No account of the authors was found.
- OSF: nothing. Harvard Dataverse and Zenodo: unrelated records only.
- openICPSR answered with an error and ICPSR refused the script, so neither was searched.
- bls.gov refuses scripts. The article page was read in a browser on 3 December 2026 and has no link to code. The three
  author pages, the agency's fact sheet on AI, its Economics Daily piece and the overview article of the 2023-33 cycle
  were read as Internet Archive copies. None holds a file made for this article.
- Table 1.12 of the 2023-33 cycle (factors affecting occupational utilization) is a regular agency table. It gives the
  direction and the reason of share changes, never a size. For 5 of the 17 occupations a reason names AI or machine
  learning: software developers, paralegals, claims adjusters, insurance appraisers and credit analysts.

## 3. What was improved
- `code/occ_stage.py` is the occupational stage, written from the agency's Handbook of Methods. An occupation's jobs in an
  industry are the industry's projected jobs times the occupation's projected share. The projected share is the 2023
  share times a change factor. The shares of each industry are then rescaled to add up to 100 percent. Self-employed
  workers are added by occupation.
- `code/from_nem.py` builds that code's inputs from the public matrix, including the change factors that the published
  2033 matrix implies.
- `code/run_checks.py` runs the checks of section 4 and a diagnostic. The diagnostic holds every industry's 2023 shares
  fixed and shows how much of each projection comes from changed staffing patterns.
- `code/inventory.py` and `code/table112.py` describe the workbook and turn Table 1.12 into rows.

The diagnostic for some of the occupations (percentage points; changes from all causes, not an effect of AI):

| Occupation | Published change 2023-33, percent | With 2023 shares fixed, percent | From changed staffing, points |
|---|---|---|---|
| Software developers | 17.9 | 12.0 | +5.9 |
| Paralegals and legal assistants | 1.2 | 2.1 | -0.9 |
| Claims adjusters, examiners, and investigators | -4.4 | 2.7 | -7.1 |
| Insurance appraisers, auto damage | -9.2 | 1.5 | -10.7 |
| Credit analysts | -3.9 | 3.3 | -7.2 |
| Personal financial advisors | 17.1 | 11.1 | +6.0 |

## 4. How it was checked
All checks were run by the census project's agents on 18 December and again on 21 December 2026. Before the two fixes
below, the second run gave the same output as the first.

- **The matrix is the one the article used: passed, 24 of 24.** All 22 rows of Tables 1 to 4 and the two percents of the
  conclusion (PDF p. 5) equal the matrix. Software developers, for example, are 1,692.1 and 1,995.7 thousand, +17.9
  percent, in both. Two more percents in the text also agree: legal services 1.6 (PDF p. 3) and computer hardware
  engineers 7.2 (PDF p. 4). This compares the agency with itself. It is not a reproduction.
- **The code returns the published 2033 totals when given the implied factors: fell short, 17 of 24.** The rule set
  before the work was 0.1 thousand for every row. Three occupations miss by just over 0.1 (database administrators,
  personal financial advisors, medical transcriptionists). Three group rows miss by 0.1 to 0.2. The total for all
  occupations misses by 2.2 thousand in 2023 and 1.2 in 2033, out of about 170 million. The causes found are rounding
  in the published cells and 205 occupations with no published self-employed row. Nothing was tuned. Over all 832
  detailed occupations, 83 are off by more than 0.1 thousand and the largest gap is 0.27. The factors are computed from
  the answer, so this tests the arithmetic only.
- **The rescaling rule, on made-up files: passed, 15 of 15.**
- **Reading against the Handbook: agrees.** The steps of the code follow its text on projected wage and salary
  employment, factors affecting demand for occupations, and self-employed workers.

Two errors were found and fixed on 21 December. Neither changes a published or computed employment number.

- The first version of the second check allowed the group rows 0.5 thousand and called that the rule set before the work.
  It reported 20 of 24. The count under the actual rule is 17 of 24.
- `occ_stage.py` ignored a factor line that matched no cell, counted a repeated cell twice, and gave negative jobs when
  factors pushed an industry's shares above 1. It now stops with a message. No run reported here was affected.

`test/test_second_check.py` covers both: its 4 tests fail on the first version and pass now.

## 5. What it does not do
- It does not reproduce the projections. The size of each AI adjustment is the judgment of the agency's analysts and is
  not published. The projected industry jobs come from a chain that starts with a licensed macroeconomic model.
- It does not measure an effect of AI. The article prints no such number: every percent is an occupation's total
  projected change. The diagnostic above mixes all reasons for a change in staffing.
- Diagnostic gaps under about one point are noise. Published cells are rounded, and 11 percent of wage and salary jobs
  sit in one residual industry that grows at a single rate.
- It does not cover the earlier stages: labor force, macroeconomy, final demand, input-output, industry jobs.

## 6. Choices the paper does not state
All are in `out/choices.tsv`, with the options and the reason. The ones that matter most:

- Change factors multiply the base share. The Handbook does not say whether the agency's estimate multiplies or adds.
- After a change, the occupations without a factor absorb the difference in proportion to their shares. The Handbook says
  only that other shares can be scaled. `--rescale all` scales every share. The switch changes nothing in the two runs
  on the matrix, where either every cell or no cell has a factor. It matters when only some cells have one, as in the test.
- Jobs outside the published detailed cells go into one residual industry, because the agency hides small and confidential
  cells. The residual keeps each occupation's wage and salary total.
- Self-employed workers are an input by occupation. An occupation with no published row counts as 0.

## 7. How to get the data
The repository holds none of the input files. All inputs that exist are public. The copies used came from the Internet Archive, since
bls.gov refuses scripts. Addresses, capture times and checksums are in `improved/inputs/SOURCES.tsv`.

- 2023-33 National Employment Matrix: https://www.bls.gov/emp/ind-occ-matrix/matrix.xlsx. That address now serves a
  different file. The Internet Archive captures of 27 September 2024 to 2 August 2025 hold the one used here.
- Handbook of Methods, Employment Projections, Calculation: https://www.bls.gov/opub/hom/emp/calculation.htm, version last
  modified on August 29, 2024.
- Table 1.12: https://www.bls.gov/emp/tables/factors-affecting-occupational-utilization.htm, capture of 1 January 2025.
- The analysts' change factors are not public. Only the agency holds them.

## 8. How to run it
Python 3 with pandas, numpy and openpyxl. Run with Python 3.11.11, pandas 2.2.3, numpy 1.26.4 and openpyxl 3.1.5. From the folder `improved/`. Save the
matrix and Table 1.12 in `inputs/` under the names below.

```
python3 code/from_nem.py inputs/matrix-2023-33.xlsx inputs/derived
python3 code/inventory.py inputs/matrix-2023-33.xlsx out
python3 code/run_checks.py inputs/derived out
python3 code/table112.py inputs/table1-12-factors-2023-33.html out
python3 test/test_occ_stage.py
python3 test/test_second_check.py
```

The two tests read the made-up files in `test/madeup/`, which are included.

`README.md` gives the input layout, for a user who has change factors to try.

## 9. Files
- `README.md` (top): what this is, where to get the original materials, running.
- `improved/`: `README.md`; `code/`, five scripts; `out/`, the choices, the inventory, the checks and their tables; `test/`, two tests,
  their made-up files and results; `inputs/SOURCES.tsv`, the addresses. The input files are not included. The two files with
  every occupation's projection are written by the commands in `improved/README.md` and not kept here.
