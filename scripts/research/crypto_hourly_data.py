"""Extra hourly inputs for the crypto hourly forecast (vault/30-Research/2026-12-01 Crypto hourly forecast.md).

Source: data.binance.vision (no key). The 1h and 15m candles come from crypto_perp_data.py.
  premium  hourly premium index (perp price against its index), BTCUSDT, complete months
  metrics  5-minute open interest and long/short ratios, BTCUSDT, one file a day from 2020-09-01

Nothing on or after END is fetched: November 2026 stays unseen until the test has been read.

  .venv/bin/python scripts/research/crypto_hourly_data.py
"""

from __future__ import annotations

import io
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crypto_perp_data as perp
import crypto_pit_data as pit

DIR = perp.CACHE / "hourly"
END = perp.END


def _csv(raw: bytes) -> list[list[str]]:
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        return [ln.split(",") for ln in z.read(z.namelist()[0]).decode("utf-8").splitlines()]


def _get_all(keys: list[str]) -> list[bytes]:
    with ThreadPoolExecutor(12) as ex:
        got = list(ex.map(lambda k: pit._get(f"{pit.CDN}/{k}"), keys))
    missing = [k for k, g in zip(keys, got, strict=True) if g is None]
    if missing:
        print(f"{len(missing)} files listed but not found, first {missing[0]}")
    return [g for g in got if g is not None]


def premium() -> pd.DataFrame:
    f = DIR / "premium_BTCUSDT.parquet"
    if f.exists():
        return pd.read_parquet(f)
    keys = [k for k in pit._list("data/futures/um/monthly/premiumIndexKlines/BTCUSDT/1h/", False) if k.endswith(".zip")]
    rows = [r for raw in _get_all(keys) for r in _csv(raw) if r and r[0].isdigit()]
    t = np.array([int(r[0]) for r in rows])
    df = pd.DataFrame({"premium": [float(r[4]) for r in rows]},
                      index=pd.to_datetime(np.where(t > 10**14, t // 1000, t), unit="ms", utc=True))
    df = df[~df.index.duplicated()].sort_index()
    df = df[df.index < END]
    df.to_parquet(f)
    return df


def metrics() -> pd.DataFrame:
    f = DIR / "metrics_BTCUSDT.parquet"
    if f.exists():
        return pd.read_parquet(f)
    df = metric_days(pd.Timestamp("2020-09-01", tz="UTC"), END)
    df.to_parquet(f)
    return df


def metric_days(start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    """The 5-minute rows of the archive's days in [start, end)."""
    keys = [k for k in pit._list("data/futures/um/daily/metrics/BTCUSDT/", False)
            if k.endswith(".zip") and start <= pd.Timestamp(k[-14:-4], tz="UTC") < end]
    rows = [r for raw in _get_all(keys) for r in _csv(raw) if r and r[0][:2] == "20"]
    num = lambda i: pd.to_numeric(pd.Series([r[i] if len(r) > i else "" for r in rows]), errors="coerce").to_numpy()
    df = pd.DataFrame({"oi": num(2), "top_ls": num(5), "ls": num(6)},
                      index=pd.to_datetime([r[0] for r in rows], utc=True))
    df = df[~df.index.duplicated()].sort_index()
    return df[(df.index >= start) & (df.index < end)]


if __name__ == "__main__":
    DIR.mkdir(parents=True, exist_ok=True)
    for name, df in (("premium", premium()), ("metrics", metrics())):
        print(name, df.shape, df.index.min(), df.index.max(), "missing", df.isna().sum().to_dict(),
              "zeros", (df == 0).sum().to_dict())
