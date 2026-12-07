"""Round 11 positioning: download Binance USDT-M daily `metrics` files for point-in-time top-100 perp member-months
and reduce each day to daily features (resumable, at most 18 requests a second).

Jobs: for every month M in the range and every member s of perp_members_100[M], every day of M; plus every day of
M-1 when s was not a member in M-1 (warm-up, so trailing features exist on its first member day).
Source file layout: https://data.binance.vision/data/futures/um/daily/metrics/<S>/<S>-metrics-<D>.zip (5-minute rows
stamped 00:00 to 23:55 of D). A row stamped T is usable from T + 5 min, so day D's features are usable at D+1 00:00.
Parsing reuses pump_round1/whale/fetch_metrics.parse. Days already cached by pump round 1 (binance_vision/metrics,
days before 2024-07-01) are read from that cache instead of downloaded again.
Output: data/cache/round11_positioning/binance_daily/<S>.parquet (one row per day), missing.jsonl (404 = real gap).

Usage: fetch_binance.py 2023-01 2026-10   (month range, inclusive)
"""
from __future__ import annotations

import json
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts" / "research" / "pump_round1" / "whale"))
import crypto_pit_data as pit  # noqa: E402
import fetch_metrics as fm  # noqa: E402  (also puts scripts/research on sys.path)

OUT = ROOT / "data" / "cache" / "round11_positioning"
DAILY = OUT / "binance_daily"
MISS = OUT / "missing.jsonl"
OLD = ROOT / "data" / "cache" / "binance_vision" / "metrics"
END = pd.Timestamp("2026-10-31")
SHORT = {"sum_open_interest": "oi", "sum_open_interest_value": "oiv", "count_toptrader_long_short_ratio": "tta",
         "sum_toptrader_long_short_ratio": "ttp", "count_long_short_ratio": "ls", "sum_taker_long_short_vol_ratio": "tk"}
RATE = 18.0
_lock = threading.Lock()
_next = [0.0]


def _wait() -> None:
    with _lock:
        now = time.monotonic()
        t = max(now, _next[0])
        _next[0] = t + 1.0 / RATE
    if t > now:
        time.sleep(t - now)


def features(df: pd.DataFrame, day: str) -> dict:
    """One day of 5-minute rows -> last, mean and count of non-empty, non-zero values per column."""
    d0 = pd.Timestamp(day, tz="UTC")
    df = df[(df.index >= d0) & (df.index < d0 + pd.Timedelta(days=1))]
    row: dict = {"day": day, "rows": len(df),
                 "last_ts": int(df.index.max().value // 1_000_000_000) if len(df) else -1}
    for c, k in SHORT.items():
        v = df[c].where(df[c] > 0).dropna() if c in df else pd.Series(dtype=float)
        row[f"{k}_last"] = float(v.iloc[-1]) if len(v) else np.nan
        row[f"{k}_mean"] = float(v.mean()) if len(v) else np.nan
        row[f"{k}_n"] = int(len(v))
    return row


def one(job: tuple[str, str]) -> dict | None:
    s, d = job
    old = OLD / s / f"{d}.parquet"
    if old.exists():
        return features(pd.read_parquet(old), d)
    _wait()
    raw = pit._get(fm.URL.format(s=s, d=d))
    return None if raw is None else features(fm.parse(raw), d)


def jobs(lo: str, hi: str) -> dict[str, list[str]]:
    mem = json.loads((ROOT / "data" / "cache" / "binance_vision" / "perp_members_100.json").read_text())
    need: dict[str, set[str]] = {}
    for m in sorted(mem):
        if not lo <= m <= hi:
            continue
        p0 = pd.Period(m, "M")
        prev = mem.get(str(p0 - 1), [])
        for s in mem[m]:
            ps = [p0] if s in prev else [p0 - 1, p0]
            for p in ps:
                for day in pd.date_range(p.start_time, p.end_time.normalize(), freq="D"):
                    if day <= END:
                        need.setdefault(s, set()).add(day.strftime("%Y-%m-%d"))
    return {s: sorted(v) for s, v in need.items()}


def main(lo: str, hi: str) -> None:
    DAILY.mkdir(parents=True, exist_ok=True)
    need = jobs(lo, hi)
    missing = {(r["sym"], r["day"]) for r in map(json.loads, open(MISS))} if MISS.exists() else set()
    total = sum(len(v) for v in need.values())
    todo_total = 0
    print("symbols", len(need), "days", total, flush=True)
    with ThreadPoolExecutor(32) as ex:
        for i, (s, days) in enumerate(sorted(need.items())):
            f = DAILY / f"{s}.parquet"
            have = pd.read_parquet(f) if f.exists() else None
            done = set(have["day"]) if have is not None else set()
            todo = [d for d in days if d not in done and (s, d) not in missing]
            if not todo:
                continue
            todo_total += len(todo)
            got = list(ex.map(one, [(s, d) for d in todo]))
            rows = [r for r in got if r is not None]
            with open(MISS, "a") as fh:
                for d, r in zip(todo, got):
                    if r is None:
                        fh.write(json.dumps({"sym": s, "day": d}) + "\n")
            if rows:
                new = pd.DataFrame(rows)
                allr = pd.concat([have, new]) if have is not None else new
                allr.sort_values("day").drop_duplicates("day", keep="last").to_parquet(f, index=False)
            print(i, s, "fetched", len(todo), "ok", len(rows), "404", len(todo) - len(rows), "cum", todo_total, flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "test":
        r = one(("ETHUSDT", "2023-05-01"))
        assert r["rows"] == 288 and r["last_ts"] == int(pd.Timestamp("2023-05-01 23:55", tz="UTC").value // 10**9)
        assert abs(r["oi_last"] - 820349.094) < 1e-6 and r["tta_n"] == 288, r
        assert one(("ETHUSDT", "2030-01-01")) is None
        j = jobs("2023-01", "2023-01")
        assert all(d <= "2023-01-31" for v in j.values() for d in v) and min(min(v) for v in j.values()) >= "2022-12-01"
        print("self-test ok", len(j), sum(map(len, j.values())))
    else:
        main(sys.argv[1], sys.argv[2])
