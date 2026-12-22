"""Rows of BLS Employment Projections Table 1.12, "Factors affecting occupational utilization, projected
2023-33", from the saved HTML page, as a TSV; and the rows of the article's case-study occupations.

Usage: python3 table112.py <table page html> <out folder>
Writes table1-12.tsv (every row) and table1-12-case-rows.tsv (the 17 case-study occupations and the two
occupations of the article's conclusion), with a column names_ai (the factor text names AI, artificial
intelligence or machine learning). The table states the direction of a share change and its reason, never a size.
"""
import html
import re
import sys
from pathlib import Path

CASES = ["15-1242", "15-1243", "15-1252", "23-1011", "23-2011", "13-1031", "13-1032", "13-2031", "13-2041",
         "13-2051", "13-2052", "17-2011", "17-2051", "17-2071", "17-2072", "17-3021", "17-3023", "31-9094", "43-4051"]
AI = re.compile(r"artificial intelligence|\bAI\b|machine learning|large language|generative", re.I)


def cells(row):
    out = []
    for c in re.findall(r"(?s)<t[dh][^>]*>(.*?)</t[dh]>", row):
        c = html.unescape(re.sub(r"<[^>]+>", " ", c))
        out.append(re.sub(r"\s+", " ", c).strip())
    return out


def main(argv):
    t = Path(argv[1]).read_bytes().decode("utf-8", "replace")
    m = re.search(r"(?s)<table[^>]*>(.*?)</table>", t)
    rows = [cells(r) for r in re.findall(r"(?s)<tr[^>]*>(.*?)</tr>", m.group(1))]
    body = [r for r in rows if len(r) == 5 and re.match(r"\d\d-\d{4}$", r[1])]
    out = Path(argv[2])
    head = "occupation_title\toccupation\tindustry_title\tindustry\tfactor\tnames_ai\n"
    lines = ["\t".join(r + ["yes" if AI.search(r[4]) else "no"]) for r in body]
    (out / "table1-12.tsv").write_text(head + "\n".join(lines) + "\n")
    case = [l for l, r in zip(lines, body) if r[1] in CASES]
    (out / "table1-12-case-rows.tsv").write_text(head + "\n".join(case) + "\n")
    print(f"rows {len(body)} (of {len(rows)} table rows); case-study rows {len(case)}; rows naming AI "
          f"{sum(1 for r in body if AI.search(r[4]))}")
    for c in CASES:
        rs = [r for r in body if r[1] == c]
        print(c, len(rs), "rows;", sum(1 for r in rs if AI.search(r[4])), "name AI;",
              "TE1000 row" if any(r[3] == "TE1000" for r in rs) else "no all-industry row")


if __name__ == "__main__":
    main(sys.argv)
