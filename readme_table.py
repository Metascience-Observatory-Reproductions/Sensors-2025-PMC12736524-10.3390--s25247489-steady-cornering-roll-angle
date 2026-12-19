"""Print the README's "Published vs generated values" table from compare.csv: the first 8 rows,
the first row of every second PDF page, and the last 5 rows of Table S1.

Run:  python readme_table.py     (after replay.py)
"""

import csv
from pathlib import Path

from replay import excel_general

HERE = Path(__file__).resolve().parent


def main():
    rows = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
    pick, seen = [], set()
    for i, r in enumerate(rows):
        first_on_page = r["pdf_page"] not in seen
        seen.add(r["pdf_page"])
        if i < 8 or i >= len(rows) - 5 or (first_on_page and int(r["pdf_page"]) % 2 == 1 and i >= 8):
            pick.append(r)
    print("| row | PDF page | Time (s) | draw | level | rollangle, published | rollangle, generated | diff |")
    print("|---:|---:|---:|---:|---:|---:|---:|---:|")
    for r in pick:
        g = float(r["rollangle_generated"])
        print(f"| {r['row']} | {r['pdf_page']} | {r['Time']} | {r['draw']} | {r['level']} | "
              f"{r['rollangle_published']} | {excel_general(g)} | {r['rollangle_diff']} |")


if __name__ == "__main__":
    main()
