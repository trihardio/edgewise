"""Crypto round 7, BASIS search: Binance USDT-M premium index klines (1h) for every coin perp, delisted included.

Source: data.binance.vision `data/futures/um/monthly/premiumIndexKlines/<SYM>/1h/<SYM>-1h-<YYYY-MM>.zip` (no key).
Months come from the archive's S3 listing, so delisted perps are in it. Only months before `--end` are fetched
(default 2024-07: the research agents never hold a holdout bar). The main session may pass a later `--end` for the
holdout look; files are merged, never re-fetched for months already cached.

Columns kept (premium as a fraction of the index, sampled every 5 s by Binance; the bar is the OHLC of those samples):
p_open, p_high, p_low, p_close, samples. Index = bar open time (UTC); a bar is usable only after open + 1h.

  .venv/bin/python -I scripts/research/crypto_round7/basis/fetch.py            # 8 parallel requests at most
"""

from __future__ import annotations

import argparse
import io
import json
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts" / "research"))
import crypto_pit_data as pit  # noqa: E402  (UA = research-client/0.1, S3 listing, 404 -> None)

OUT = pit.CACHE / "premium_1h"
PREFIX = "data/futures/um/monthly/premiumIndexKlines/"
COLS = ["p_open", "p_high", "p_low", "p_close", "samples"]


def _frame(raw: bytes) -> pd.DataFrame:
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        txt = z.read(next(n for n in z.namelist() if n.endswith(".csv"))).decode("utf-8")
    rows = [ln.split(",") for ln in txt.splitlines() if ln and ln[0].isdigit()]
    if not rows:
        return pd.DataFrame(columns=COLS)
    a = np.asarray([[float(x) for x in r[:9]] for r in rows])
    t = a[:, 0].astype("int64")
    idx = pd.to_datetime(np.where(t > 10**14, t // 1000, t), unit="ms", utc=True)
    df = pd.DataFrame({"p_open": a[:, 1], "p_high": a[:, 2], "p_low": a[:, 3], "p_close": a[:, 4],
                       "samples": a[:, 8]}, index=idx)
    df.index.name = "time"
    return df


def fetch_symbol(sym: str, end: str) -> tuple[str, int, int]:
    """(symbol, months fetched now, rows stored)."""
    out = OUT / f"{sym}.parquet"
    old = pd.read_parquet(out) if out.exists() else None
    have = set(old.index.strftime("%Y-%m")) if old is not None else set()
    keys = [k for k in pit._list(f"{PREFIX}{sym}/1h/", False) if k.endswith(".zip")]
    want = [k for k in keys if k[-11:-4] < end and k[-11:-4] not in have]
    parts = [_frame(raw) for k in want if (raw := pit._get(f"{pit.CDN}/{k}"))]
    parts = [p for p in parts if not p.empty]
    if not parts:
        return sym, 0, 0 if old is None else len(old)
    df = pd.concat(([old] if old is not None else []) + parts)
    df = df[~df.index.duplicated(keep="last")].sort_index()
    df = df[df.index < pd.Timestamp(end + "-01", tz="UTC")]
    tmp = out.with_suffix(".tmp")
    df.to_parquet(tmp)
    tmp.replace(out)
    return sym, len(parts), len(df)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--end", default="2024-07", help="first month NOT fetched (YYYY-MM)")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    listed = sorted(p.rstrip("/").rsplit("/", 1)[-1] for p in pit._list(PREFIX, True))
    coins = set(json.loads((pit.CACHE / "perp_coin_symbols.json").read_text()))
    syms = [s for s in listed if s in coins]
    print(f"{len(listed)} perps in the archive, {len(syms)} coin perps", flush=True)
    t0, done, months = time.time(), 0, 0
    with ThreadPoolExecutor(min(a.workers, 8)) as ex:
        for sym, n, rows in ex.map(lambda s: fetch_symbol(s, a.end), syms):
            done += 1
            months += n
            if done % 50 == 0:
                print(f"{done}/{len(syms)} symbols, {months} months, {time.time() - t0:.0f}s", flush=True)
    print(f"done: {len(syms)} symbols, {months} months fetched, {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
