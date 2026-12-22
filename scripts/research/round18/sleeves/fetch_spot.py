"""Binance spot 1d monthly archives with taker buys: fetch_spot.py design|sealed. Design = 2020-01..2023-12."""
import io, sys, urllib.error, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
SPOT = HERE.parents[3] / "data/cache/binance_vision/spot_1d"
mode = sys.argv[1]
a, b = {"design": ("2020-01", "2023-12"), "sealed": ("2024-01", "2026-11")}[mode]
out = HERE / "cache" / f"spot_{mode}"
out.mkdir(parents=True, exist_ok=True)


def one(sym, m):
    u = f"https://data.binance.vision/data/spot/monthly/klines/{sym}/1d/{sym}-1d-{m}.zip"
    for k in range(4):
        try:
            z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(u, timeout=30).read()))
            d = pd.read_csv(z.open(z.namelist()[0]), header=None)
            return d[pd.to_numeric(d[0], errors="coerce").notna()].astype(float)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
        except Exception:
            pass
    return "err"


def coin(sym):
    p = out / f"{sym}.parquet"
    if p.exists():
        return 0
    t = pd.read_parquet(SPOT / f"{sym}.parquet", columns=["close"]).index
    ms = [str(m) for m in pd.period_range(max(a, str(t[0])[:7]), min(b, str(t[-1])[:7]), freq="M")]
    got = [one(sym, m) for m in ms]
    err = sum(isinstance(g, str) for g in got)
    if err:
        print("ERR", sym, err, flush=True)
        return err
    got = [g for g in got if g is not None]
    if got:
        d = pd.concat(got)
        ms_ = d[0].where(d[0] < 1e14, d[0] / 1000)       # the archive switched to microseconds in 2025
        d.index = pd.to_datetime(ms_.astype("int64"), unit="ms", utc=True)
        pd.DataFrame({"close": d[4], "qv": d[7], "n": d[8], "tbq": d[10]}).to_parquet(p)
    return 0


syms = sorted(p.stem for p in SPOT.glob("*USDT.parquet"))
with ThreadPoolExecutor(24) as ex:
    e = sum(ex.map(coin, syms))
print("done", len(list(out.glob("*.parquet"))), "of", len(syms), "errors", e)
