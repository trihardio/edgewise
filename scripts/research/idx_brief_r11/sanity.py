"""Bar sanity for the round 11 series, by year, before any of them is used. No IHSG outcome is read.

    .venv/bin/python scripts/research/idx_brief_r11/sanity.py

Per symbol and year: bars; opens that are zero or missing; opens equal to the previous close (an index whose "open" is
only yesterday's close carries no morning news); flat bars (open = high = low = close); closes unchanged from the day
before; spike-and-back days (a close-to-close move of 4% or more, at least three quarters undone the next day).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[3] / "data" / "cache" / "brief_r11"
SHOW = ["^N225", "^KS11", "^AXJO", "^TWII", "^HSI", "000001.SS", "ES=F", "NQ=F", "CPO=F", "MTF=F"]


def table(h: pd.DataFrame) -> pd.DataFrame:
    h = h.sort_values("date").set_index("date")
    prev = h["close"].shift(1)
    r = h["close"].pct_change()
    back = (r.abs() >= 0.04) & (np.sign(r.shift(-1)) == -np.sign(r)) & (r.shift(-1).abs() >= 0.75 * r.abs())
    t = pd.DataFrame({
        "bars": 1,
        "open0": (~(h["open"] > 0)).astype(int),
        "open=prev": (np.isclose(h["open"], prev, rtol=1e-6)).astype(int),
        "flat": ((h["open"] == h["high"]) & (h["high"] == h["low"]) & (h["low"] == h["close"])).astype(int),
        "same_close": (np.isclose(h["close"], prev, rtol=1e-9)).astype(int),
        "spike_back": back.astype(int),
        "gap_abs_med_bp": (h["open"] / prev - 1).abs() * 1e4,
    }, index=h.index)
    g = t.groupby(t.index.year)
    out = g[["bars", "open0", "open=prev", "flat", "same_close", "spike_back"]].sum()
    out["gap_abs_med_bp"] = g["gap_abs_med_bp"].median().round(1)
    return out


def main() -> None:
    y = pd.read_parquet(OUT / "yahoo_ohlc.parquet")
    today = pd.Timestamp.now(tz="Asia/Jakarta").normalize().tz_localize(None)
    y = y[(y["date"] < today) & y["close"].notna()]
    for sym in SHOW:
        t = table(y[y["symbol"] == sym])
        t = t[t.index >= 2004]
        print(f"\n{sym}: years 2004 on, {int(t['bars'].sum())} bars")
        # one line per four-year block keeps the print short; the worst single year is named beside it
        for a in range(2004, 2027, 4):
            b = t[(t.index >= a) & (t.index < a + 4)]
            if b.empty:
                continue
            n = b["bars"].sum()
            worst = (b["open=prev"] / b["bars"]).idxmax()
            print(f"  {a}-{min(a + 3, 2026)} bars {n:4d} open0 {b['open0'].sum():3d} open=prev {b['open=prev'].sum():4d} "
                  f"({100 * b['open=prev'].sum() / n:4.1f}%, worst {worst}) flat {b['flat'].sum():3d} same_close {b['same_close'].sum():3d} "
                  f"spike_back {b['spike_back'].sum():2d} median|gap| {b['gap_abs_med_bp'].median():5.1f} bp")
    h = pd.read_parquet(OUT / "lse_sp500_1h.parquet").set_index("time")
    r = h["close"].pct_change()
    print(f"\nLSE SP500 futures 1h: {len(h)} bars {h.index[0]} to {h.index[-1]}")
    for yr, g in h.groupby(h.index.year):
        days = pd.Series(g.index.normalize().unique())
        wk = days[days.dt.dayofweek < 5]
        has00 = g.index[g.index.hour == 0].normalize().unique()
        print(f"  {yr} bars {len(g):5d} weekdays {len(wk):3d} with a 00:00 UTC bar {len(set(has00) & set(wk)):3d} zero-volume {int((g['volume'] <= 0).sum()):3d} "
              f"flat {int((g['high'] == g['low']).sum()):3d} max|1h move| {100 * r[g.index].abs().max():.2f}% moves>3% {int((r[g.index].abs() > 0.03).sum())}")
    big = r[r.abs() > 0.03]
    print("  1h moves over 3%:", [(str(t)[:16], round(100 * v, 2)) for t, v in big.items()][:14])
    b = pd.read_parquet(OUT / "bis_policy_id.parquet")
    s = pd.Series(pd.to_numeric(b["OBS_VALUE"], errors="coerce").to_numpy(), index=pd.to_datetime(b["TIME_PERIOD"])).dropna()
    ch = s.diff()[s.diff().abs() > 0]
    print(f"\nBIS policy rate, Indonesia: {len(s)} days {s.index[0].date()} to {s.index[-1].date()}, {len(ch)} changes;"
          f" by weekday {ch.groupby(ch.index.dayofweek).size().to_dict()}; last five {[(str(t.date()), v) for t, v in ch.tail(5).items()]}")
    print("  changes per year:", ch.groupby(ch.index.year).size().to_dict())


if __name__ == "__main__":
    main()
