"""Statistics and trial log, copied in behaviour from the on-chain lab's lib.py."""
import csv
from pathlib import Path


def st(r, ann=365):
    r = r.dropna()
    e = (1 + r).cumprod()
    y = len(r) / ann
    return dict(cagr=round(float(e.iloc[-1] ** (1 / y) - 1) * 100, 1), sh=round(float(r.mean() / r.std() * ann ** .5), 2) if r.std() > 0 else 0,
                dd=round(float((1 - e / e.cummax().clip(lower=1)).max() * 100), 1))


def yr(r):
    return " ".join(f"{y % 100}:{x * 100:+.0f}" for y, x in ((1 + r).groupby(r.index.year).prod() - 1).items())


def log(family, rows):
    p = Path(__file__).resolve().parent / "trials.csv"
    new = not p.exists()
    with p.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["family", "name", "cagr", "sharpe", "max_dd", "note"])
        for r in rows:
            w.writerow([family, r["name"], r.get("cagr", ""), r.get("sh", ""), r.get("dd", ""), r.get("note", "")])


def ex_best(r):
    """yearly growth without the best calendar year"""
    g = (1 + r).groupby(r.index.year).prod()
    return st(r[r.index.year != g.idxmax()])["cagr"]
