"""Deribit option trades (prints) in the hour after each Friday's 08:00 UTC expiry, BTC and ETH, from
history.deribit.com (public, include_old=true). The public history reaches back only to 2024-11-21 00:00 UTC
(measured 2026-12-11: earlier windows return no trades, by currency or by instrument).

Keeps up to 3,000 trades per (Friday, coin). Writes cache/prints/<coin>_<date>.csv.
Run: .venv/bin/python -I scripts/research/round14/w3_options/fetch_prints.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from common import CACHE, HISTORY, get_json  # noqa: E402

DIR = CACHE / "prints"
DIR.mkdir(exist_ok=True)
COLS = ["timestamp", "instrument_name", "price", "mark_price", "iv", "index_price", "direction", "amount"]

if __name__ == "__main__":
    fridays = pd.date_range("2024-11-22", "2026-12-11", freq="W-FRI", tz="UTC")
    for d in fridays:
        for coin in ("BTC", "ETH"):
            path = DIR / f"{coin}_{d.date()}.csv"
            if path.exists():
                continue
            t0 = int((d + pd.Timedelta(hours=8)).timestamp() * 1000)
            t1 = t0 + 3_600_000
            rows: list[dict] = []
            start = t0
            for _ in range(3):
                res = get_json(HISTORY, "get_last_trades_by_currency_and_time",
                               {"currency": coin, "kind": "option", "start_timestamp": start, "end_timestamp": t1,
                                "count": 1000, "include_old": "true", "sorting": "asc"}, sleep=0.3)
                tr = res.get("trades")
                if not isinstance(tr, list):
                    raise RuntimeError("trades payload missing")
                rows += tr
                if not res.get("has_more") or not tr:
                    break
                start = tr[-1]["timestamp"] + 1
            df = pd.DataFrame(rows)
            if len(df):
                df = df[COLS].drop_duplicates()
            df.to_csv(path, index=False)
        print(d.date(), flush=True)
