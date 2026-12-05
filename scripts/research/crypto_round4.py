"""Crypto round 4: actual funding, every point-in-time coin (no survivor limit), and panels for parts A and B.

Protocol: vault/30-Research/2026-11-30 Crypto strategies round 4, fewer stop-outs.md (written before any result).

  .venv/bin/python scripts/research/crypto_round4.py funding     # public archive only, no live API calls
"""

from __future__ import annotations

import io
import json
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crypto_perp_data as perp
import crypto_pit_data as pit

# Its own folder: pit.fetch_funding also adds the open month from the live API, and its files are read as complete.
FUND = perp.CACHE / "funding_archive"
HOLD = pd.Timestamp("2025-01-01", tz="UTC")
FLOOR_8H = 0.0001


def coins(before: str = "9999") -> dict[str, list[str]]:
    """{coin: the months it was in the point-in-time top 100}, every coin, months before `before` (YYYY-MM)."""
    out: dict[str, list[str]] = {}
    for m, v in perp.members().items():
        for c in v if m < before else ():
            out.setdefault(c, []).append(m)
    return out


def fetch_funding(sym: str) -> int:
    out = FUND / f"{sym}.parquet"
    if out.exists():
        return 0
    rows = []
    for k in pit._list(f"data/futures/um/monthly/fundingRate/{sym}/", False):
        raw = pit._get(f"{pit.CDN}/{k}") if k.endswith(".zip") else None
        if not raw:
            continue
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            txt = z.read(next(n for n in z.namelist() if n.endswith(".csv"))).decode("utf-8")
        for ln in txt.splitlines():
            p = ln.split(",")
            if p[0].isdigit():
                rows.append((int(p[0]), float(p[-1])))  # calc_time, funding_interval_hours, last_funding_rate
    if not rows:
        return -1
    df = pd.DataFrame(rows, columns=["t", "rate"]).drop_duplicates("t").sort_values("t")
    df.index = pd.to_datetime(df.pop("t"), unit="ms", utc=True)
    df.to_parquet(out)
    return len(df)


def funding(sym: str) -> pd.Series | None:
    f = FUND / f"{sym}.parquet"
    return pd.read_parquet(f)["rate"] if f.exists() else None


def funding_hourly(sym: str, idx: pd.DatetimeIndex) -> tuple[np.ndarray, np.ndarray]:
    """For hourly bars `idx`: (the rate settled at each bar's open, the last rate known at its open). Where the archive
    has nothing within 24 hours, the cost is the 0.01% per 8h floor for both sides, marked by NaN in the first array."""
    s = funding(sym)
    if s is None or s.empty:
        return np.full(len(idx), np.nan), np.full(len(idx), np.nan)
    t = s.index.round("1h")  # settlements are stamped a few milliseconds after the hour
    per = s.groupby(t).sum()
    last = per.reindex(idx, method="ffill", tolerance=pd.Timedelta("24h")).to_numpy(float)
    paid = per.reindex(idx).fillna(0.0).to_numpy(float)
    return np.where(np.isnan(last), np.nan, paid), last


def main() -> None:
    if sys.argv[1:] != ["funding"]:
        raise SystemExit(__doc__)
    FUND.mkdir(parents=True, exist_ok=True)
    syms, t0, none = sorted(coins()), time.time(), []
    with ThreadPoolExecutor(12) as ex:
        for n, (s, got) in enumerate(zip(syms, ex.map(fetch_funding, syms), strict=True), 1):
            if got < 0:
                none.append(s)
            if n % 100 == 0:
                print(f"{n}/{len(syms)} {time.time() - t0:.0f}s", flush=True)
    print(json.dumps({"coins": len(syms), "no_archive": none, "seconds": round(time.time() - t0)}))


if __name__ == "__main__":
    main()
