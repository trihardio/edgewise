"""Round 13 W4 event table (PREREG Deviation 1): CPI dates from round 9's ALFRED file (read-only, reproduced for 41
months by fetch_events.py), FOMC scheduled statements from the saved federalreserve.gov pages, NFP placed by the BLS
convention and confirmed by BTC perp quote volume in the 08:30 New York minute (volume only, no returns).

  .venv/bin/python -I scripts/research/crypto_round13/build_events.py
Writes data/results/research/crypto_round13/events.csv and nfp_dates.csv (every candidate with its volume ratio).
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_events as fe  # noqa: E402
from lib import CACHE, OUT, ROOT  # noqa: E402

NY = "America/New_York"


def vol_ratio(qv: pd.Series, day: pd.Timestamp, hhmm: str, skip: set) -> float:
    t = pd.Timestamp(f"{day.date()} {hhmm}").tz_localize(NY).tz_convert("UTC")
    if t not in qv.index:
        return float("nan")
    ref = []
    for k in range(-30, 31):
        d = day + pd.Timedelta(days=k)
        if k == 0 or d.weekday() >= 5 or d.date() in skip:
            continue
        u = pd.Timestamp(f"{d.date()} {hhmm}").tz_localize(NY).tz_convert("UTC")
        if u in qv.index:
            ref.append(qv[u])
    return float(qv[t] / max(np.median(ref), 1.0)) if ref else float("nan")


def main() -> None:
    cpi = pd.read_csv(ROOT / "data" / "results" / "research" / "round9" / "sentiment" / "cpi_release_dates.csv",
                      parse_dates=["ref_month", "release_date"])
    cpi = cpi[(cpi["ref_month"] >= "2019-12-01") & (cpi["ref_month"] <= "2026-10-01")]
    rows = [{"kind": "CPI", "ref_month": r.ref_month.date(), "date": r.release_date.date(), "local": "08:30"} for r in cpi.itertuples()]
    rows += [{"kind": "FOMC", "ref_month": None, "date": d.date(), "local": "14:00"} for d in fe.fomc()]
    cpi_days = set(cpi["release_date"].dt.date)
    fomc_days = {d.date() for d in fe.fomc()}
    qv = pd.read_parquet(CACHE / "perp_1m" / "BTCUSDT.parquet", columns=["quote_volume"])["quote_volume"]
    cand_rows = []
    for m in pd.date_range("2019-12-01", "2026-11-01", freq="MS"):
        d12 = m + pd.Timedelta(days=11)
        sat = d12 + pd.Timedelta(days=(5 - d12.weekday()) % 7)        # Saturday ending the Sun-Sat week of the 12th
        cands = [sat + pd.Timedelta(days=20), sat + pd.Timedelta(days=27)]
        skip_base = cpi_days | fomc_days
        best = None
        for c in cands:
            if c.date() in cpi_days or c > pd.Timestamp("2026-12-10"):
                continue
            r = vol_ratio(qv, c, "08:30", skip_base | {x.date() for x in cands})
            cand_rows.append({"ref_month": m.date(), "candidate": c.date(), "ratio": r})
            if np.isfinite(r) and (best is None or r > best[1]):
                best = (c, r)
        if best is not None and best[1] >= 3:
            rows.append({"kind": "NFP", "ref_month": m.date(), "date": best[0].date(), "local": "08:30"})
    ev = pd.DataFrame(rows)
    ev["t_utc"] = [pd.Timestamp(f"{d} {h}").tz_localize(NY).tz_convert("UTC") for d, h in zip(ev["date"], ev["local"])]
    ev = ev[ev["t_utc"] >= pd.Timestamp("2020-01-01", tz="UTC")].sort_values("t_utc").drop_duplicates(["kind", "date"])
    ev.to_csv(OUT / "events.csv", index=False)
    pd.DataFrame(cand_rows).to_csv(OUT / "nfp_dates.csv", index=False)
    print(ev.groupby([pd.to_datetime(ev["date"]).dt.year, "kind"]).size().unstack().to_string())


if __name__ == "__main__":
    main()
