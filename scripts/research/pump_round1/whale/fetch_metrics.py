"""Fetch Binance USDT-M daily `metrics` files for the coin-days in OUT/needed_days.json (all dated before 2024-07-01).

Source: https://data.binance.vision/data/futures/um/daily/metrics/<SYM>/<SYM>-metrics-<YYYY-MM-DD>.zip (no key, plain
client header, at most 4 requests at a time, hard cap 60,000 files). Each day is parsed in memory (zip never written to
disk), sorted by create_time and cached as data/cache/binance_vision/metrics/<SYM>/<YYYY-MM-DD>.parquet. A 404 is
logged to OUT/fetch_missing.jsonl and not retried.
"""

from __future__ import annotations

import io
import json
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import crypto_pit_data as pit  # noqa: E402

CAP = 60_000
URL = "https://data.binance.vision/data/futures/um/daily/metrics/{s}/{s}-metrics-{d}.zip"
MISS = lib.OUT / "fetch_missing.jsonl"


def parse(raw: bytes) -> pd.DataFrame:
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        txt = z.read(z.namelist()[0]).decode("utf-8")
    df = pd.read_csv(io.StringIO(txt))
    t = df["create_time"]
    ts = pd.to_datetime(t, unit="ms", utc=True) if pd.api.types.is_numeric_dtype(t) else pd.to_datetime(t, utc=True)
    df.index = pd.DatetimeIndex(ts, name="time")
    df = df[lib.MCOLS].apply(pd.to_numeric, errors="coerce").sort_index()
    return df[~df.index.duplicated(keep="last")]


def one(job: tuple[str, str]) -> tuple[str, str, int]:
    s, d = job
    assert pd.Timestamp(d, tz="UTC") < lib.CUT
    raw = pit._get(URL.format(s=s, d=d))
    if raw is None:
        return s, d, -1
    df = parse(raw)
    df = df[df.index < lib.CUT]
    assert df.empty or df.index.max() < lib.CUT
    out = lib.MCACHE / s / f"{d}.parquet"
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out)
    return s, d, len(df)


def main() -> None:
    need = json.loads((lib.OUT / "needed_days.json").read_text())
    missing = {(r["sym"], r["day"]) for r in map(json.loads, open(MISS))} if MISS.exists() else set()
    jobs = [(s, d) for s, days in need.items() for d in days
            if not (lib.MCACHE / s / f"{d}.parquet").exists() and (s, d) not in missing]
    total = sum(len(v) for v in need.values())
    assert total <= CAP, total
    print("needed", total, "to fetch", len(jobs), flush=True)
    n_ok = n_miss = 0
    with ThreadPoolExecutor(4) as ex:
        for k, (s, d, n) in enumerate(ex.map(one, jobs)):
            if n < 0:
                n_miss += 1
                lib.log({"sym": s, "day": d}, MISS.name)
            else:
                n_ok += 1
            if k % 1000 == 0:
                print(k, "ok", n_ok, "missing", n_miss, flush=True)
    print("done ok", n_ok, "missing", n_miss)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        print(one(("BTCUSDT", "2021-12-15")), lib.metrics("BTCUSDT").head(3).to_string())
    else:
        main()
