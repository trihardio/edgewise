"""Scout round 8: do Yahoo/yfinance dividends, splits and first-bar dates exist for .JK tickers?

Only entries/events dated 2018-01-01 or later are printed or counted (the pre-2018 IDX window is the holdout).
Run: .venv/bin/python scripts/research/round8/scout-idx-events/fetch_yf_actions.py
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import pandas as pd
import yfinance as yf

OUT = Path(__file__).resolve().parents[4] / "data/results/research/round8/scout-idx-events"
CUT = pd.Timestamp("2018-01-01")
TICKERS = ["BBCA", "BBRI", "BMRI", "TLKM", "ASII", "UNVR", "ADRO", "PTBA", "ITMG", "HMSP", "ICBP", "INDF", "GGRM", "SMGR",
           "BBNI", "ANTM", "INCO", "UNTR", "AKRA", "MEDC", "GOTO", "BUKA", "BREN", "AMMN", "CUAN", "PGAS", "ELSA", "BSDE"]


def main() -> None:
    rows, split_rows = [], []
    for t in TICKERS:
        tk = yf.Ticker(f"{t}.JK")
        try:
            div = tk.dividends
            spl = tk.splits
        except Exception as e:  # noqa: BLE001
            print(t, "ERR", repr(e)[:100])
            continue
        d = div[div.index.tz_localize(None) >= CUT] if len(div) else div
        s = spl[spl.index.tz_localize(None) >= CUT] if len(spl) else spl
        rows.append({"t": t, "n_div_since_2018": int(len(d)), "div_first_any": str(div.index.min().date()) if len(div) else None,
                     "n_split_since_2018": int(len(s))})
        for ix, v in d.items():
            split_rows.append({"t": t, "ex": str(ix.date()), "div": float(v)})
        time.sleep(0.4)
    df = pd.DataFrame(rows)
    print(df.to_string(index=False))
    pd.DataFrame(split_rows).to_csv(OUT / "yf_dividends_sample_2018plus.csv", index=False)
    print("saved", len(split_rows), "dividend rows (>=2018)")


if __name__ == "__main__":
    sys.exit(main())
