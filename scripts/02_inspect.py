"""
02_inspect.py
Looks inside every Excel file in data/raw and writes, for each sheet:
its name, how many rows and columns it has, and its first 8 rows.
Output: docs/raw_file_inspection.txt
We read this before writing the cleaning script, so we know the real column names.
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "docs" / "raw_file_inspection.txt"

pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 60)
pd.set_option("display.max_colwidth", 40)

lines = []
for f in sorted(RAW.rglob("*.xlsx")):
    lines.append("=" * 100)
    lines.append(f"FILE: {f.relative_to(RAW)}")
    sheets = pd.read_excel(f, sheet_name=None, header=None, dtype=str)
    for sheet_name, df in sheets.items():
        lines.append("-" * 100)
        lines.append(f"SHEET: {sheet_name}   rows: {len(df)}   cols: {df.shape[1]}")
        lines.append(df.head(8).to_string())

OUT.write_text("\n".join(lines), encoding="utf-8")
print(f"Done. Wrote {OUT}")