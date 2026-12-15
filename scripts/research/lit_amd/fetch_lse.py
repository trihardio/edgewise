"""LIT AMD research: 1m bars for NQ (CME Nasdaq-100 futures) and forex majors from LSE Data (free key in .env).

One SHA-checked parquet per symbol and calendar year in data/cache/lit_amd/raw/ (git-ignored). Years already on disk
are skipped. LSE's own estimate() is read first; a year with no stored bars is skipped and reported.
Run: .venv/bin/python scripts/research/lit_amd/fetch_lse.py
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

import pandas as pd

from edgewise.data import lse

RAW = Path("data/cache/lit_amd/raw")
SETS = [  # (market, LSE symbol, our file tag, first year)
    ("futures", "NASDAQ100", "NQ", 2011),
    ("futures", "SP500", "ES", 2017),  # SMT partner for NQ (the video reads NQ against ES)
    ("forex", "EUR_USD", "EURUSD", 2011),
    ("forex", "GBP_USD", "GBPUSD", 2011),
    ("forex", "USD_JPY", "USDJPY", 2011),
    ("forex", "AUD_USD", "AUDUSD", 2011),
]
LAST_YEAR = 2026


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    c = lse.client()
    only = set(sys.argv[1:])
    for market, sym, tag, first in SETS:
        if only and tag not in only:
            continue
        for y in range(first, LAST_YEAR + 1):
            dest = RAW / f"{tag}_1m_{y}.parquet"
            if dest.exists():
                continue
            start, end = f"{y}-01-01", (f"{y}-12-31" if y < LAST_YEAR else "2026-12-11")
            try:
                est = c.estimate(market, sym, "1m", start, end)
                if not est.get("estimated_bytes"):
                    print(f"{tag} {y}: no stored bars ({est.get('basis', '')[:80]})", flush=True)
                    continue
                p = c.download(market, sym, "1m", start, end, format="parquet", dest=str(dest))
                d = pd.read_parquet(p, columns=["time"])
                print(f"{tag} {y}: {len(d)} bars {d.time.min()} → {d.time.max()}", flush=True)
            except Exception as e:  # keep going: one refused year must not stop the rest
                print(f"{tag} {y}: FAILED {type(e).__name__}: {str(e)[:200]}", flush=True)
            time.sleep(1.5)  # stay well under the free plan's 60 calls a minute


if __name__ == "__main__":
    main()
