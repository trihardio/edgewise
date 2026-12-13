"""Deribit option-chain snapshots at 00:00 UTC on the 1st of each month, 2019-06 .. 2026-12, from Tardis.dev's free
first-day-of-month sample files (no key). Only the first few MB of each day file are read (HTTP Range): the file opens
with one record per listed instrument (Deribit's book state at 00:00 UTC), so the snapshot needs no more.

Keeps BTC- and ETH- inverse options only (one row per instrument, the first record of the day). Writes
cache/tardis/<YYYY-MM-01>.csv. Checks: exchange == deribit, no new BTC/ETH symbol in the second half of the chunk
(else the chunk was too short and is refetched bigger).

Run: .venv/bin/python -I scripts/research/round14/w3_options/fetch_tardis.py
"""

from __future__ import annotations

import csv
import io
import sys
import time
import urllib.error
import urllib.request
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from common import CACHE, UA  # noqa: E402

DIR = CACHE / "tardis"
DIR.mkdir(exist_ok=True)
KEEP = ["symbol", "timestamp", "type", "strike_price", "expiration", "open_interest", "bid_price", "bid_amount", "bid_iv",
        "ask_price", "ask_amount", "ask_iv", "mark_price", "mark_iv", "underlying_index", "underlying_price", "delta"]


def chunk(day: str, nbytes: int) -> list[dict]:
    url = f"https://datasets.tardis.dev/v1/deribit/options_chain/{day}/OPTIONS.csv.gz"
    req = urllib.request.Request(url, headers={**UA, "Range": f"bytes=0-{nbytes - 1}"})
    for k in range(6):  # Tardis answers 429 when asked too fast: back off and retry
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                raw = r.read()
            break
        except urllib.error.HTTPError as e:
            if e.code != 429 or k == 5:
                raise
            time.sleep(60 * (k + 1))
    txt = zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(raw).decode(errors="ignore")
    return list(csv.DictReader(io.StringIO(txt[: txt.rfind("\n")])))


def snapshot(day: str) -> pd.DataFrame:
    for nb in (3_000_000, 8_000_000, 20_000_000):
        rows = chunk(day, nb)
        if not rows or rows[0].get("exchange") != "deribit":
            raise RuntimeError(f"{day}: unexpected payload")
        first: dict[str, dict] = {}
        last_new = 0
        for i, r in enumerate(rows):
            s = r["symbol"]
            if (s.startswith("BTC-") or s.startswith("ETH-")) and s not in first:
                first[s] = r
                last_new = i
        if first and last_new < len(rows) // 2:
            break
        time.sleep(20)
    else:
        raise RuntimeError(f"{day}: snapshot did not settle")
    df = pd.DataFrame([{k: r[k] for k in KEEP} for r in first.values()])
    return df


if __name__ == "__main__":
    months = pd.date_range("2019-06-01", "2026-12-01", freq="MS")
    for m in months:
        path = DIR / f"{m.date()}.csv"
        if path.exists():
            continue
        df = snapshot(m.strftime("%Y/%m/%d"))
        df.to_csv(path, index=False)
        print(m.date(), len(df), "BTC", int(df.symbol.str.startswith("BTC").sum()), flush=True)
        time.sleep(20)
