"""What Yahoo's daily endpoint serves for the Asian indexes on one morning, at set Jakarta times.

    .venv/bin/python scripts/research/idx_brief_r11/feed_watch.py 07:25 08:22 08:40

For each time: the last three daily bars (open, close) of each index, appended to feed_watch_out.txt. Asked because
on 2026-12-09 at 06:02 and 06:54 Jakarta the bar of the session that ended the day before came back with no close.
"""
from __future__ import annotations

import sys
import time
import warnings
from pathlib import Path

import pandas as pd

warnings.filterwarnings("ignore")
SYMS = ["^N225", "^KS11", "^TWII", "^HSI", "000001.SS", "^AXJO"]
OUT = Path(__file__).resolve().parent / "feed_watch_out.txt"


def look() -> str:
    import yfinance as yf

    raw = yf.download(SYMS, period="5d", interval="1d", auto_adjust=False, group_by="ticker", threads=True, progress=False)
    lines = [f"at {pd.Timestamp.now(tz='Asia/Jakarta'):%Y-%m-%d %H:%M} Jakarta"]
    for s in SYMS:
        t = raw[s][["Open", "Close"]].tail(3)
        lines.append(f"  {s:10s} " + " | ".join(f"{str(i)[:10]} o {r.Open:.1f} c {r.Close:.1f}" for i, r in t.iterrows()))
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    for hhmm in sys.argv[1:]:
        due = pd.Timestamp.now(tz="Asia/Jakarta").normalize() + pd.Timedelta(f"{hhmm}:00")
        while pd.Timestamp.now(tz="Asia/Jakarta") < due:
            time.sleep(30)
        with OUT.open("a") as fh:
            fh.write(look())
