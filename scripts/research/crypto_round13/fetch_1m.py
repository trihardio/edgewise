"""Round 13 W4 data D1 and D2: Binance USDT-M perp 1-minute klines and funding for BTCUSDT and ETHUSDT.

Source: data.binance.vision (monthly zips 2020-01..2026-11, daily zips from 2026-12-01), REST fapi/v1/klines only for a
day the archive lacks, REST fapi/v1/fundingRate for funding after the shared cache ends (2026-11-27). No key.
Stored in data/cache/round13_crypto/ (perp_1m/<SYM>.parquet, funding/<SYM>.parquet, raw zips kept for audit).

  .venv/bin/python -I scripts/research/crypto_round13/fetch_1m.py
"""

from __future__ import annotations

import io
import json
import sys
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
CACHE = ROOT / "data" / "cache" / "round13_crypto"
CDN = "https://data.binance.vision/data/futures/um"
FAPI = "https://fapi.binance.com/fapi/v1"
UA = {"User-Agent": "research-client/0.1"}
SYMS = ["BTCUSDT", "ETHUSDT"]
COLS = ["open_time", "open", "high", "low", "close", "volume", "close_time", "quote_volume", "trades",
        "tb_base", "tb_quote", "ignore"]
LAST_DAY = pd.Timestamp("2026-12-10", tz="UTC")   # last full UTC day that can be closed on 2026-12-11


def get(url: str, tries: int = 4) -> bytes | None:
    """Bytes, or None for a 404. Retries other errors politely."""
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (400, 404):
                return None
            time.sleep(2.0 * (k + 1))
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            time.sleep(2.0 * (k + 1))
    raise RuntimeError(f"failed {url}")


def frame(rows: list[list]) -> pd.DataFrame:
    df = pd.DataFrame(rows, columns=COLS).apply(pd.to_numeric, errors="coerce")
    t = df["open_time"].astype("int64")
    df.index = pd.to_datetime(np.where(t > 10**14, t // 1000, t), unit="ms", utc=True)
    df.index.name = "time"
    return df[["open", "high", "low", "close", "volume", "quote_volume", "trades", "tb_quote"]]


def zip_rows(raw: bytes) -> list[list]:
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        txt = z.read(z.namelist()[0]).decode("utf-8")
    return [ln.split(",")[:12] for ln in txt.splitlines() if ln and ln[0].isdigit()]


def archive(sym: str, kind: str, stamp: str) -> pd.DataFrame | None:
    raw_dir = CACHE / "raw" / sym
    raw_dir.mkdir(parents=True, exist_ok=True)
    f = raw_dir / f"{sym}-1m-{stamp}.zip"
    if not f.exists():
        raw = get(f"{CDN}/{kind}/klines/{sym}/1m/{sym}-1m-{stamp}.zip")
        if raw is None:
            return None
        zipfile.ZipFile(io.BytesIO(raw)).testzip()  # payload check: a real zip, not an error page
        f.write_bytes(raw)
        time.sleep(0.2)
    rows = zip_rows(f.read_bytes())
    return frame(rows) if rows else None


def rest_day(sym: str, day: pd.Timestamp) -> pd.DataFrame:
    out, start, end = [], int(day.timestamp() * 1000), int((day + pd.Timedelta("1D")).timestamp() * 1000)
    while start < end:
        raw = get(f"{FAPI}/klines?symbol={sym}&interval=1m&startTime={start}&endTime={end - 1}&limit=1500")
        data = json.loads(raw)
        if not isinstance(data, list):   # a refusal sent as JSON: never cache it
            raise RuntimeError(f"REST refusal {sym} {day}: {str(data)[:120]}")
        if not data:
            break
        out += [r[:12] for r in data]
        start = int(data[-1][0]) + 60_000
        time.sleep(0.3)
    return frame(out)


def fetch_bars(sym: str) -> pd.DataFrame:
    parts, missing = [], []
    for m in pd.period_range("2020-01", "2026-11", freq="M"):
        d = archive(sym, "monthly", str(m))
        if d is None:
            missing.append(str(m))
        else:
            parts.append(d)
    for day in pd.date_range(pd.Timestamp("2026-12-01", tz="UTC"), LAST_DAY, freq="D"):
        d = archive(sym, "daily", f"{day:%Y-%m-%d}")
        if d is None:
            d = rest_day(sym, day)
            print(sym, day.date(), "from REST", len(d), flush=True)
        parts.append(d)
    df = pd.concat(parts)
    df = df[~df.index.duplicated(keep="last")].sort_index()
    # whole days a monthly zip lacks: fill from the daily archive (round 9 found such gaps on the 1h files)
    full = pd.date_range(df.index[0].normalize(), LAST_DAY + pd.Timedelta("1D"), freq="1min", inclusive="left")
    gap_days = sorted({t.normalize() for t in full.difference(df.index)})
    filled = []
    for day in gap_days:
        miss = full[(full >= day) & (full < day + pd.Timedelta("1D"))].difference(df.index)
        if len(miss) < 60:      # short gaps inside a day are left as gaps (reported by sanity)
            continue
        d = archive(sym, "daily", f"{day:%Y-%m-%d}")
        if d is not None and len(d):
            filled.append(d[~d.index.isin(df.index)])
    if filled:
        df = pd.concat([df, *filled]).sort_index()
    df = df[df.index < LAST_DAY + pd.Timedelta("1D")]
    print(sym, "rows", len(df), "first", df.index[0], "last", df.index[-1], "monthly missing", missing,
          "days refilled", len(filled), flush=True)
    return df


def fetch_funding(sym: str) -> pd.DataFrame:
    start = int(pd.Timestamp("2026-11-20", tz="UTC").timestamp() * 1000)
    raw = get(f"{FAPI}/fundingRate?symbol={sym}&startTime={start}&limit=1000")
    data = json.loads(raw)
    if not isinstance(data, list) or not data or "fundingRate" not in data[0]:
        raise RuntimeError(f"funding refusal {sym}: {str(data)[:120]}")
    f = pd.DataFrame(data)
    f.index = pd.to_datetime(f["fundingTime"].astype("int64"), unit="ms", utc=True)
    f.index.name = "t"
    return f[["fundingRate"]].astype(float).rename(columns={"fundingRate": "rate"})


def main() -> None:
    (CACHE / "perp_1m").mkdir(parents=True, exist_ok=True)
    (CACHE / "funding").mkdir(parents=True, exist_ok=True)
    for sym in SYMS:
        out = CACHE / "perp_1m" / f"{sym}.parquet"
        if not out.exists():
            fetch_bars(sym).to_parquet(out)
        fo = CACHE / "funding" / f"{sym}.parquet"
        if not fo.exists():
            fetch_funding(sym).to_parquet(fo)
    print("done", flush=True)


if __name__ == "__main__":
    sys.exit(main())
