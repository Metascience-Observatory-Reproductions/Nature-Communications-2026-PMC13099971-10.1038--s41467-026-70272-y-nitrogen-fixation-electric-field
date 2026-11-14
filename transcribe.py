"""Transcribe sheet 'Figure 1e' of the source-data workbook (sources/41467_2026_70272_MOESM3_ESM.xlsx,
the paper's Source Data file) into fig1e.csv, keeping every row and the paper's column names.
Needs openpyxl (only for this step; the transcription is already in the repo)."""
import csv
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
wb = openpyxl.load_workbook(HERE / "sources" / "41467_2026_70272_MOESM3_ESM.xlsx", read_only=True)
rows = list(wb["Figure 1e"].iter_rows(values_only=True))
with open(HERE / "fig1e.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    for r in rows:
        w.writerow(["" if v is None else v for v in r])
print(len(rows) - 1, "data rows written")
