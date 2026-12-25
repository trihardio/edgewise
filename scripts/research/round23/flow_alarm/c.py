"""Shared pieces of lab flow_alarm."""
import csv, sys, warnings; sys.dont_write_bytecode = True; warnings.filterwarnings("ignore")
from pathlib import Path
import numpy as np, pandas as pd
ME = Path(__file__).resolve().parent; RS = ME.parents[1]; ROOT = ME.parents[3]; D = ME / "data"; D.mkdir(exist_ok=True); FB = ME.parent / "flow_backup"
sh = lambda x: float(np.nanmean(x) / np.nanstd(x) * 365 ** .5) if np.nanstd(x) > 0 else 0.
def log(rows):
    f = ME / "trials.csv"; new = not f.exists()
    with open(f, "a", newline="", encoding="utf-8") as h:
        w = csv.writer(h)
        if new: w.writerow(["step", "version", "result", "note"])
        w.writerows(rows)
