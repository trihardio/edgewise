"""Crypto round 12: fetch 1m and 1h perp bars for every coin in the paper ledger (trades and unfilled orders), from 26 h
before its first order to 24 h after its last close (or now), through the app's own load_ohlcv (the broker's source).

Kept in data/cache/round12/<SYMBOL>_<tf>.parquet. Usage: fetch.py [1m|1h ...]. Public endpoints only.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
from ledger import load

from edgewise.data.market import load_ohlcv

CACHE = ROOT / "data" / "cache" / "round12"
CACHE.mkdir(parents=True, exist_ok=True)


def spans() -> dict[str, tuple[float, float]]:
    tr, un, _ = load()
    now = time.time() - 120
    out: dict[str, list[float]] = {}
    for _, x in tr.iterrows():
        a = x["placed"] if pd.notna(x["placed"]) else x["opened"]
        out.setdefault(x["symbol"], []).extend([a, min(x["closed"] + 86400, now)])
    for _, x in un.iterrows():
        out.setdefault(x["symbol"], []).extend([x["created"], min((x["ended"] or x["expires"]) + 86400, now)])
    return {s: (min(v) - 26 * 3600, max(v)) for s, v in out.items()}


def path(sym: str, tf: str) -> Path:
    return CACHE / f"{sym.replace(':', '-')}_{tf}.parquet"


def main(tfs: list[str]) -> None:
    sp = spans()
    print(len(sp), "symbols", flush=True)
    for tf in tfs:
        for i, (s, (a, b)) in enumerate(sorted(sp.items())):
            p = path(s, tf)
            if p.exists():
                continue
            fmt = "%Y-%m-%dT%H:%M:%S"
            try:
                df = load_ohlcv(s, tf, pd.Timestamp(a, unit="s").strftime(fmt), pd.Timestamp(b, unit="s").strftime(fmt))
            except Exception as e:  # noqa: BLE001  one coin's error is logged, not fatal
                print("ERR", s, tf, repr(e)[:160], flush=True)
                continue
            df.to_parquet(p)
            print(i, s, tf, len(df), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:] or ["1h", "1m"])
