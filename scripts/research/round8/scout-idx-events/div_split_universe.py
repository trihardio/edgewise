"""Scout round 8: dividends and splits for every cached IDX symbol from Yahoo (yfinance, auto_adjust=False), 2018-01-01 onwards only.

Why: how many dividend / split events a year does the free source give across the whole IDX list, are the ex-dates real
(raw close falls on the ex-date), how big is the cash yield, and how much of it does the ex-date drop take back (descriptive only,
no strategy return, no trade rule). Pre-2018 data are never requested (holdout window).
Output: data/results/research/round8/scout-idx-events/yf_div_events_2018plus.csv and yf_split_events_2018plus.csv
"""
from __future__ import annotations

import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import yfinance as yf

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "data/results/research/round8/scout-idx-events"
START = "2018-01-01"


def one(sym: str):
    for attempt in range(2):
        try:
            h = yf.Ticker(f"{sym}.JK").history(start=START, auto_adjust=False, actions=True, raise_errors=False)
            break
        except Exception:  # noqa: BLE001
            time.sleep(1.5)
            h = None
    if h is None or h.empty:
        return sym, None, None, 0
    h.index = h.index.tz_localize(None).normalize()
    c = h["Close"]
    divs, spls = [], []
    for ex, row in h[h["Dividends"] > 0].iterrows():
        i = h.index.get_loc(ex)
        if i == 0:
            continue
        cum = h.index[i - 1]
        divs.append({"sym": sym, "ex": ex, "cum": cum, "div": row["Dividends"], "cum_close": c.iloc[i - 1], "ex_close": c.iloc[i],
                     "vol_cum": h["Volume"].iloc[i - 1]})
    for ex, row in h[h["Stock Splits"] > 0].iterrows():
        spls.append({"sym": sym, "ex": ex, "ratio": row["Stock Splits"]})
    return sym, divs, spls, len(h)


def main() -> None:
    syms = sorted({re.match(r"IDX-(.+?)_1d_", p.name).group(1) for p in (ROOT / "data/cache").glob("IDX-*_1d_*.csv")})
    print("symbols", len(syms), flush=True)
    D, S, empty = [], [], []
    with ThreadPoolExecutor(3) as ex:
        for k, (sym, d, s, n) in enumerate(ex.map(one, syms)):
            if d is None:
                empty.append(sym)
                continue
            D += d
            S += s
            if k % 100 == 0:
                print(k, sym, n, flush=True)
    dd, ss = pd.DataFrame(D), pd.DataFrame(S)
    dd.to_csv(OUT / "yf_div_events_2018plus.csv", index=False)
    ss.to_csv(OUT / "yf_split_events_2018plus.csv", index=False)
    print("done: div events", len(dd), "split events", len(ss), "symbols with no data", len(empty), flush=True)


if __name__ == "__main__":
    sys.exit(main())
