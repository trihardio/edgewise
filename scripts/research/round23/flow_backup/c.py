"""Shared pieces of lab flow_backup: round 19's Flow Book panel and signals, its 17 facts and groups, account helpers, and a trial log."""
import csv, sys, warnings; sys.dont_write_bytecode = True; warnings.filterwarnings("ignore")
from pathlib import Path
import numpy as np, pandas as pd
ME = Path(__file__).resolve().parent; RS = ME.parents[1]; ROOT = ME.parents[3]; D = ME / "data"; D.mkdir(exist_ok=True); CN = RS / "round22/crypto_new"; CB = RS / "round22/coin_books_2"
sh = lambda x: 0. if len(x) < 20 or np.std(x) == 0 else float(np.mean(x) / np.std(x) * 365 ** .5)
def st(x):
    x = np.asarray(x, float); e = np.cumprod(1 + x); return dict(cagr=100 * (e[-1] ** (365 / len(x)) - 1), sh=sh(x), dd=100 * (1 - e / np.maximum.accumulate(np.r_[1., e])[1:]).max())
def yrs(x, f="y"): return " ".join(f"{k % 100}:{100 * ((1 + g).prod() - 1):+.0f}" if f == "y" else f"{k % 100}:{sh(g):.1f}" for k, g in x.groupby(x.index.year))
def line(nm, x, x2=None): s = st(x); print(f"{nm:44s} {s['cagr']:6.1f}% Sh {s['sh']:5.2f} dd {s['dd']:4.1f}" + (f" 2x {st(x2)['cagr']:5.1f}/{st(x2)['sh']:.2f}" if x2 is not None else "") + " | " + yrs(x), flush=True); return s
def tst(d): return float(d.mean() / d.std() * len(d) ** .5) if d.std() > 0 else 0.
def log(rows):
    f = ME / "trials.csv"; new = not f.exists()
    with open(f, "a", newline="", encoding="utf-8") as h:
        w = csv.writer(h)
        if new: w.writerow(["idea", "version", "cagr_pct", "sharpe", "max_dd_pct", "note"])
        w.writerows(rows)
def flow():
    """core, v2, Panel and Sig of round 19"""
    sys.path.insert(0, str(RS / "round19/flowbook")); import core, v2
    P = core.Panel(); return core, v2, P, core.Sig(P)
