"""Fetch Binance USDT-M 5-minute metrics (open interest, long/short ratios, taker ratio) from data.binance.vision.

ETHUSDT 2021-12-01 (archive start, probed 2026-12-13) .. 2026-12-10; BTCUSDT 2026-11-01 .. 2026-12-10 (the shared
cache ends 2026-10-31). Raw zips cached in data/raw_metrics/<SYM>/; a body that is not a zip (an HTTP-200 refusal)
is rejected and not cached.  .venv/bin/python -I scripts/research/round15/w1_majors_micro/fetch_metrics.py
"""
from __future__ import annotations

import io
import json
import sys
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE / "data" / "raw_metrics"
URL = "https://data.binance.vision/data/futures/um/daily/metrics/{s}/{s}-metrics-{d}.zip"
COLS = ["create_time", "symbol", "oi", "oi_value", "top_acc_ls", "top_ls", "ls", "taker_ls"]


def get(sym: str, day: str) -> tuple[str, str]:
    f = RAW / sym / f"{day}.zip"
    if f.exists():
        return day, "cached"
    try:
        with urllib.request.urlopen(URL.format(s=sym, d=day), timeout=60) as r:
            body = r.read()
    except Exception as e:  # 404 = no file that day
        return day, f"err {getattr(e, 'code', e)}"
    if body[:2] != b"PK":
        return day, "not a zip"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(body)
    return day, "ok"


def build(sym: str) -> pd.DataFrame:
    parts = []
    for f in sorted((RAW / sym).glob("*.zip")):
        with zipfile.ZipFile(f) as z:
            raw = z.read(z.namelist()[0]).decode()
        df = pd.read_csv(io.StringIO(raw), header=None, names=COLS)
        df = df[df["create_time"].astype(str).str[:2] == "20"]
        parts.append(df)
    df = pd.concat(parts)
    df.index = pd.to_datetime(df.pop("create_time"), utc=True)
    df = df.drop(columns="symbol").apply(pd.to_numeric, errors="coerce")
    return df[~df.index.duplicated()].sort_index()


if __name__ == "__main__":
    jobs = {"ETHUSDT": ("2021-12-01", "2026-12-10"), "BTCUSDT": ("2026-11-01", "2026-12-10")}
    log = {}
    for sym, (a, b) in jobs.items():
        days = [d.strftime("%Y-%m-%d") for d in pd.date_range(a, b, freq="D")]
        with ThreadPoolExecutor(12) as ex:
            res = list(ex.map(lambda d: get(sym, d), days))
        bad = [r for r in res if r[1] not in ("ok", "cached")]
        log[sym] = {"days": len(days), "missing": bad}
        df = build(sym)
        df.to_parquet(HERE / "data" / f"metrics_{sym}.parquet")
        log[sym].update({"rows": int(len(df)), "first": str(df.index.min()), "last": str(df.index.max())})
    (HERE / "data" / "fetch_log.json").write_text(json.dumps(log, indent=1))
    print(json.dumps({k: {kk: (vv if kk != "missing" else vv[:10]) for kk, vv in v.items()} for k, v in log.items()})[:2000])
