"""Replaces the filt rows of trials.csv by those of the finished run."""
import csv
import re
from pathlib import Path

H = Path(__file__).resolve().parent
keep = [r for r in open(H / "trials.csv") if not r.startswith("filt,")]
rows, book = [], ""
for ln in open(H / "data/filt.txt"):
    m = re.search(r"^(.*?)\s+sr\s*(-?[\d.]+) cagr\s*(-?[\d.]+) dd\s*([\d.]+) vol\s*([\d.]+).*\| (.*)$", ln)
    if m:
        book = m[1].strip() if ln[0] in "FWB" else book
        rows.append(["filt", f"{book} {m[1].strip()}", "2022-01-01", "2026-11-30", m[2], m[3], m[4], m[5], m[6]])
with open(H / "trials.csv", "w", newline="") as f:
    f.writelines(keep)
    csv.writer(f).writerows(rows)
print("filt rows", len(rows), "trials", len(keep) + len(rows) - 1)
