"""Fetch Binance USDT-M perp SOLUSDT 1m klines (data.binance.vision monthly zips, daily zips for the last partial
month) into data/perp_1m/SOLUSDT.parquet, same columns as data/cache/round13_crypto/perp_1m. Also SOL funding from the
shared cache is used as is. Sanity printed: rows, span, zero opens, flat bars by year, gaps.
Run with python -I (downloaded files are data only)."""
from __future__ import annotations

import io
import sys
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE / "data" / "raw_sol"
RAW.mkdir(parents=True, exist_ok=True)
SYM = sys.argv[1] if len(sys.argv) > 1 else "SOLUSDT"
BASE = "https://data.binance.vision/data/futures/um"


def get(url: str, dest: Path) -> bool:
    if dest.exists() and dest.stat().st_size > 1000:
        return True
    try:
        b = urllib.request.urlopen(url, timeout=60).read()
    except Exception as e:  # noqa: BLE001
        print("miss", url.rsplit("/", 1)[-1], str(e)[:60])
        return False
    zipfile.ZipFile(io.BytesIO(b)).testzip()  # rejects an error page saved as a zip
    dest.write_bytes(b)
    return True


def read(p: Path) -> pd.DataFrame:
    z = zipfile.ZipFile(p)
    raw = z.read(z.namelist()[0])
    first = raw[:20].decode()
    df = pd.read_csv(io.BytesIO(raw), header=0 if first.startswith("open_time") else None)
    df = df.iloc[:, :11]
    df.columns = ["t", "open", "high", "low", "close", "volume", "ct", "quote_volume", "trades", "tb_base", "tb_quote"]
    return df


files = []
for m in pd.period_range("2020-09", "2026-11", freq="M"):
    f = RAW / f"{SYM}-1m-{m}.zip"
    if get(f"{BASE}/monthly/klines/{SYM}/1m/{SYM}-1m-{m}.zip", f):
        files.append(f)
# the 2022-02 and 2022-03 monthly zips miss these days (gap check); their daily zips exist
for d in [*pd.date_range("2022-02-26", "2022-02-28"), *pd.date_range("2022-04-01", "2022-04-02"),
          *pd.date_range("2026-12-01", "2026-12-10")]:
    f = RAW / f"{SYM}-1m-{d.date()}.zip"
    if get(f"{BASE}/daily/klines/{SYM}/1m/{SYM}-1m-{d.date()}.zip", f):
        files.append(f)
df = pd.concat([read(f) for f in files])
df.index = pd.to_datetime(df.pop("t").astype("int64"), unit="ms", utc=True)
df = df[~df.index.duplicated()].sort_index()
df = df[["open", "high", "low", "close", "volume", "quote_volume", "trades", "tb_quote"]].astype(float)
out = HERE / "data" / "perp_1m"
out.mkdir(exist_ok=True)
df.to_parquet(out / f"{SYM}.parquet")
y = df.index.year
print(SYM, len(df), df.index.min(), df.index.max(), "zero opens", int((df.open <= 0).sum()))
print("flat bars by year", (df.high == df.low).groupby(y).mean().round(4).to_dict())
gap = df.index.to_series().diff().dt.total_seconds().div(60)
print("gaps > 5 min", int((gap > 5).sum()), "largest", float(gap.max()))
