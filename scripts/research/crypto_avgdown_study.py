"""Crypto averaging-down study (2026-12-04): the IDX design (scripts/research/idx_avgdown_study.py) on crypto spot longs.

Question: for a spot long already in drawdown (no leverage, no funding), HOLD vs CUT vs ADD blind vs ADD on confirmation
(reclaim, + volume, + breadth). Engine shared with scripts/research/us_avgdown_study.py (same events, policies, exits,
controls, bootstrap, lookahead checks); only data, costs, liquidity, breadth, D and the split change. Rules fixed in
PARAMS before any result was seen; one pass, no tuning.

Data: Binance spot daily bars (UTC) from data/cache/binance_vision/spot_1d (scripts/research/crypto_pit_data.py, the
public archive data.binance.vision, delisted pairs included), for every coin that was ever in the point-in-time top 40
(`crypto_pit_data.pit_members()`, cached data/cache/binance_vision/pit_top40.json: on the first day of each month the
40 coins with the most USDT quote volume over the 30 days before it, from bars closed before that day). Nothing is
downloaded. A pair whose bars have a hole longer than 7 days (a delisting and later relisting under the same ticker, e.g.
LUNAUSDT) is split at the hole into separate series: the part before the hole is a series whose data stops.
- An event counts only if the coin was in that month's top-40 list (month of the event day); BTCUSDT is never an event.
- Closes only (as IDX/US): a decision on the close of day t fills at the close of the next day with volume > 0.
- Event: close_t <= (1-D) x max(close over the coin's prior 60 daily bars) and the previous close was above that
  threshold; liquid at t (20-day mean USDT quote volume >= $5m); member that month. Re-arm after 60 own bars.
  D in {0.30, 0.40, 0.50} (crypto falls are bigger). P0 = that 60-bar high; the holder owns 1 unit bought at P0.
- Policies, exits (X0, X1 10% stop), horizons N = 60, 120, 250 daily bars (calendar days: crypto trades every day, so
  120 bars is about 4 months, not the 6 months of 120 stock sessions): as in the US/IDX scripts.
- Breadth: each day, the share of that month's listed coins (BTC included) with a bar that day and at least 50 own bars
  whose close is above their own 50-day mean close (that day's close included, nothing later). Fewer than 10 such coins
  = NaN (counts as false for R3/R4, as in IDX).
- Costs: 0.1% a side (config/markets.yaml crypto spot_taker_pct 0.10); the config's alt slippage (10 bps) is not added.
- Data stopping inside the horizon (delisted or a hole): two bounds, valued at its last close ("last") and at zero
  ("zero"); the same bound is applied to the controls.
- Controls: (a) same coins on random liquid member days (10 per event, seed 7), as-written and causal variants;
  (b) every other liquid member coin (BTC included) bought at the same fill close and sold at the same horizon close.
- Bootstrap 1,000 resamples of event months (seed 11), 90% interval. Splits by event date: 2023+ and 2017-22.

Run (repo root):  PYTHONPATH=src .venv/bin/python scripts/research/crypto_avgdown_study.py
Writes data/results/crypto_avgdown_study.json and .txt (refuses to overwrite either).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crypto_pit_data as pit
import us_avgdown_study as eng

PARAMS = {
    "D": [0.30, 0.40, 0.50], "lookback_high": 60, "rearm": 60, "horizons": [60, 120, 250],
    "add_frac": 0.5, "trigger_window": 40, "ma": 20, "vol_mult": 1.2, "breadth_ma": 50, "breadth_min": 0.40,
    "breadth_min_valid": 10, "liq_min_value": 5e6, "liq_window": 20, "min_price": 0.0, "cost": 0.001, "stop": 0.10,
    "control_per_event": 10, "control_gap": 60, "control_seed": 7, "boot_n": 1000, "boot_seed": 11,
    "split": "2023-01-01", "split_labels": ["2023+", "2017-22"], "calendar_min_stocks": 1, "bounds": ["last", "zero"],
    "gap_days": 7, "no_event": "BTCUSDT", "members_file": "data/cache/binance_vision/pit_top40.json",
}
OUT = eng.OUT


def load_crypto(P):
    members = pit.pit_members()  # cached point-in-time top 40 (no refresh)
    ever = sorted({s for v in members.values() for s in v})
    frames, base, missing, holes = {}, {}, [], []
    for s in ever:
        d = pit.load(s, "1d")
        if d is None or d.empty:
            missing.append(s)
            continue
        d = d.copy()
        d.index = d.index.tz_convert("UTC").tz_localize(None).normalize()
        d = d[~d.index.duplicated(keep="last")].sort_index()
        d["liq"], d["px"] = d["quote_volume"], d["close"]
        seg = np.r_[0, np.cumsum(np.diff(d.index.values).astype("timedelta64[D]").astype(int) > P["gap_days"])]
        for k in np.unique(seg):
            name = s if k == 0 else f"{s}#{k + 1}"
            frames[name], base[name] = d[seg == k], s
            if k:
                holes.append([s, str(d.index[seg == k][0].date())])
    return members, ever, frames, base, missing, holes


def main():
    for f in ("crypto_avgdown_study.json", "crypto_avgdown_study.txt"):
        if (OUT / f).exists():
            sys.exit(f"{OUT / f} exists: refusing to overwrite (move it away first)")
    t0 = time.time()
    P = PARAMS
    members, ever, frames, base, missing, holes = load_crypto(P)
    syms = sorted(frames)
    allb = pd.concat({s: f for s, f in frames.items()}, names=["sym", "date"])
    cnt = allb.groupby(level="date").size()
    cal = cnt.index[cnt >= P["calendar_min_stocks"]].sort_values()
    month = cal.strftime("%Y-%m")
    mset = {m: set(v) for m, v in members.items()}
    mem = np.array([[base[s] in mset.get(m, ()) for s in syms] for m in month])
    no_event = [s for s in syms if base[s] == P["no_event"]]
    A = eng.arrays(syms, frames, cal, P, mem=mem, no_event=no_event)
    br, nbr = eng.breadth(A, P)
    end = cal[-1]
    dead = {s: str(frames[s].index[-1].date()) for s in syms if frames[s].index[-1] < end - pd.Timedelta(days=7)}
    res = {"params": P, "panel": {
        "coins_ever_in_top40": len(ever), "series_after_hole_split": len(syms), "missing_bars": missing,
        "holes_over_7_days": holes, "series_ending_before_panel_end": len(dead), "dead_series": dead,
        "member_months": f"{min(members)}..{max(members)}",
        "members_per_month_first_12": [len(members[m]) for m in sorted(members)[:12]],
        "sessions": A["T"], "first": str(cal[0].date()), "last": str(end.date()), "bars_off_calendar": A["off_cal"],
        "breadth_nan_days": int(np.isnan(br).sum()),
        "breadth_first_valid": str(cal[np.nonzero(~np.isnan(br))[0][0]].date()),
        "breadth_coins_median": int(np.median(nbr)), "fetched": 0},
        "bar_sanity": eng.bar_sanity(allb, A, cal, syms, frames)}
    eng.analyse(A, cal, br, P, res)
    res["runtime_s"] = round(time.time() - t0, 1)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "crypto_avgdown_study.json").write_text(json.dumps(res, indent=1, default=str))
    (OUT / "crypto_avgdown_study.txt").write_text(eng.report(res, P, "Crypto (Binance spot, point-in-time top 40) averaging-down study"))
    print(f"done in {res['runtime_s']}s -> {OUT / 'crypto_avgdown_study.txt'}")


if __name__ == "__main__":
    main()
