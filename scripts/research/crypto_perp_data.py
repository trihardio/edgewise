"""Binance USDT-M perpetual candles for every coin ever listed (delisted included), with taker buy volume.

Crypto round 3 (2026-11-29, vault/30-Research/2026-11-29 Crypto strategies round 3, managed exits.md).
Source: data.binance.vision, data/futures/um/monthly/klines (no key). Complete months only, up to END (exclusive).
Stocks, indexes, commodities and pre-market contracts are left out: names that Binance's exchangeInfo marks as not COIN,
plus crypto_universe.NOT_COINS. Candles are closed. `taker` = the share of quote volume bought at market (0 to 1).

Point-in-time list (`members`): on the first day of each month, the TOP_N perps by quote volume over the 30 days before,
among those with at least 30 days of candles and a trade in the last 3 days. Known at that month's first 00:00 UTC.

  .venv/bin/python -I scripts/research/crypto_perp_data.py fetch --tf 1h
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crypto_pit_data as pit

from edgewise.data import binance_budget

CACHE = pit.CACHE
END = pd.Timestamp("2026-11-01", tz="UTC")
TOP_N = 100
KEEP = ["open", "high", "low", "close", "volume", "quote_volume", "taker"]


def symbols(refresh: bool = False) -> list[str]:
    f = CACHE / "perp_coin_symbols.json"
    if f.exists() and not refresh:
        return json.loads(f.read_text())
    listed = [p.rstrip("/").rsplit("/", 1)[-1] for p in pit._list("data/futures/um/monthly/klines/", True)]
    import urllib.request
    req = urllib.request.Request("https://fapi.binance.com/fapi/v1/exchangeInfo", headers=pit.UA)
    with binance_budget.urlopen(req, timeout=30) as r:
        info = json.loads(r.read())
    other = {s["symbol"] for s in info["symbols"] if s.get("underlyingType", "COIN") != "COIN"}
    out = sorted(s for s in listed if pit.is_coin(s) and s not in other)
    f.write_text(json.dumps(out))
    return out


def _frame(raw: bytes) -> pd.DataFrame:
    import io
    import zipfile
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        txt = z.read(z.namelist()[0]).decode("utf-8")
    rows = [ln.split(",")[:12] for ln in txt.splitlines() if ln and ln[0].isdigit()]
    if not rows:
        return pd.DataFrame(columns=KEEP)
    df = pd.DataFrame(rows, columns=pit.COLS).apply(pd.to_numeric, errors="coerce")
    t = df["open_time"].astype("int64")
    df.index = pd.to_datetime(np.where(t > 10**14, t // 1000, t), unit="ms", utc=True)
    df.index.name = "time"
    df["taker"] = (df["tb_quote"] / df["quote_volume"].where(df["quote_volume"] > 0)).clip(0, 1)
    return df[KEEP]


def fetch_symbol(sym: str, tf: str) -> int:
    out = CACHE / f"perp_{tf}" / f"{sym}.parquet"
    if out.exists():
        return 0
    keys = [k for k in pit._list(f"data/futures/um/monthly/klines/{sym}/{tf}/", False) if k.endswith(".zip")]
    parts = [_frame(raw) for k in keys if (raw := pit._get(f"{pit.CDN}/{k}"))]
    parts = [p for p in parts if not p.empty]
    if not parts:
        return 0
    df = pd.concat(parts)
    df = df[~df.index.duplicated(keep="last")].sort_index()
    df = df[df.index < END]
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp")
    df.to_parquet(tmp)
    tmp.replace(out)
    return len(df)


def load(sym: str, tf: str) -> pd.DataFrame | None:
    """Candles that traded. A delisted coin's file can end in months of flat, zero-volume bars; those are dropped."""
    f = CACHE / f"perp_{tf}" / f"{sym}.parquet"
    if not f.exists():
        return None
    df = pd.read_parquet(f)
    return df[df["quote_volume"] > 0]


def members(top_n: int = TOP_N, refresh: bool = False) -> dict[str, list[str]]:
    f = CACHE / f"perp_members_{top_n}.json"
    if f.exists() and not refresh:
        return json.loads(f.read_text())
    daily = {}
    for s in symbols():
        df = load(s, "1h")
        if df is not None and len(df):
            daily[s] = df["quote_volume"].resample("1D").sum()
    vol = pd.DataFrame(daily)
    out = {}
    for m in pd.date_range(vol.index[0] + pd.Timedelta("31D"), END, freq="MS"):
        w = vol[(vol.index >= m - pd.Timedelta("30D")) & (vol.index < m)]
        ok = (w.notna().sum() >= 30) & (w.tail(3).sum() > 0)
        out[f"{m:%Y-%m}"] = list(w.loc[:, ok].sum().nlargest(top_n).index)
    f.write_text(json.dumps(out))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["fetch"])
    ap.add_argument("--tf", default="1h")
    ap.add_argument("--top", type=int, help="only the coins listed in the most member months before 2025 (needs the 1h data)")
    a = ap.parse_args()
    syms, t0 = symbols(), time.time()
    if a.top:
        n: dict[str, int] = {}
        for m, v in members().items():
            for c in v if m < "2025-01" else ():
                n[c] = n.get(c, 0) + 1
        syms = sorted(n, key=lambda c: (-n[c], c))[:a.top]
    print(f"{len(syms)} coins", flush=True)
    with ThreadPoolExecutor(16) as ex:
        for n, _ in enumerate(ex.map(lambda s: fetch_symbol(s, a.tf), syms), 1):
            if n % 100 == 0:
                print(f"{n}/{len(syms)} {time.time() - t0:.0f}s", flush=True)
    m = members(refresh=True) if a.tf == "1h" else {}
    print(f"done in {time.time() - t0:.0f}s; member months {len(m)}")


if __name__ == "__main__":
    main()
