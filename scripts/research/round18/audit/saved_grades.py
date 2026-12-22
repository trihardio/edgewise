"""Grades of the saved tests under the code given (src_orig | src): python saved_grades.py src"""
import sys, warnings; warnings.filterwarnings("ignore")
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent / "cache/repo" / sys.argv[1]))
from edgewise.backtest import grade
for g in grade.strategy_grades():
    r = g["results"][0]; print(g["slug"][:40], g["grade"], g["score"], "|", "; ".join(x[:95] for x in r["reasons"] if "Out of date" in x or "whole entry" in x))
