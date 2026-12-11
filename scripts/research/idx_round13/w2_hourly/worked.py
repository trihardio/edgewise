"""Worked days: for each family, one filled signal in window A (live clock) and one in B (Kaggle clock), with the
day's bars, session roles, the order and the result. Design windows only. Writes worked_days.txt."""
from __future__ import annotations

import sys

import pandas as pd

import families as F
import run
from data import OUT, source_of

COLS = ["hour", "pos", "first", "s1end", "s2first", "lastc", "auction", "open", "high", "low", "close", "pc", "M"]


def show(w: str, name: str) -> str:
    v = F.VERSIONS[name]
    S = run.load(source_of(w))
    r = run.new_rows(v, w)
    f = r[r["filled"]] if not r.empty else r
    if f.empty:
        return f"{name} {w}: no fill\n"
    x = f.iloc[len(f) // 2]
    ap, A, arr = S["st"][x["symbol"]]
    od = F.make(ap, int(x["i"]), v, arr)
    days = sorted({ap["dayn"].iloc[int(x["i"])], ap["dayn"].iloc[int(x["e_i"])], ap["dayn"].iloc[int(x["x_i"])]})
    sub = ap[ap["dayn"].isin(range(days[0], days[-1] + 1))][COLS].copy()
    sub.index = sub.index.tz_convert("Asia/Jakarta").strftime("%a %Y-%m-%d %H:%M")
    keep = {k: od[k] for k in od if k not in ("exit_when",)}
    return (f"== {name} window {w} ({source_of(w)} clock) {x['symbol']}  signal {A.t[int(x['i'])].tz_convert('Asia/Jakarta')}\n"
            f"order {keep}\nfill {x['entry_time'].tz_convert('Asia/Jakarta')} at {x['entry']:.0f}  stop {x['stop']:.0f}  "
            f"target {x['target']:.0f}  exit {x['exit_time'].tz_convert('Asia/Jakarta')} at {x['exit']:.0f} ({x['reason']})  "
            f"R {x['R']:.3f}  net {x['pct']:.2f}%\n{sub.round(4).to_string()}\n\n")


if __name__ == "__main__":
    names = sys.argv[1:] or ["N1a", "N2a", "N3a", "N4a", "N5b"]
    txt = "".join(show(w, n) for n in names for w in ("A", "B"))
    (OUT / "worked_days.txt").write_text(txt)
    print(txt[:3800])
