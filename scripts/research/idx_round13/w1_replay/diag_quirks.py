"""Data-quirk counts for Part A.2 / B, plus a clearly labelled DIAGNOSTIC (not a verdict) of what the Monday/holiday NaN in
prior_period() costs the three prior-day strategies. -> OUT/quirks.json"""
from __future__ import annotations

import json
import pickle

import numpy as np
import pandas as pd

import w1_common as w
from edgewise.ta import library as lib

res: dict = {}
for window in ("design", "replay"):
    U = pickle.load(open(w.OUT / "universe.pkl", "rb"))[window]
    codes = list(U["top60"].columns[U["top60"].any()])
    tot = {"bars": 0, "h0_vol0": 0, "h0": 0, "close_bar": 0, "close_flat": 0, "h10": 0, "h10_prev_not_0900": 0,
           "h10_prevvw_nan": 0, "mon_or_post_holiday_bars": 0, "pdh_nan_bars": 0, "pdh_nan_bars_not_first_session": 0}
    clock = {}
    for c in codes:
        df = w.bars(window, c)
        mem = w.member_mask(df, U["top60"][c])
        if len(df) < 400:
            continue
        loc = df.index.tz_convert(w.TZ)
        day = loc.normalize().tz_localize(None)
        h = loc.hour
        sel = mem
        tot["bars"] += int(sel.sum())
        m0 = sel & (h == 9)
        tot["h0"] += int(m0.sum()); tot["h0_vol0"] += int((m0 & (df["volume"].to_numpy() == 0)).sum())
        last_h = pd.Series(h, index=df.index).groupby(day).transform("max").to_numpy()
        mc = sel & (h == last_h) & (h >= 15)
        tot["close_bar"] += int(mc.sum())
        flat = (df["open"] == df["high"]) & (df["high"] == df["low"])
        tot["close_flat"] += int((mc & flat.to_numpy()).sum())
        # 10:00 bars: is the previous bar the same-day 09:00 bar? is prev(vwap) defined?
        prev_day = np.r_[None, day[:-1]]
        prev_h = np.r_[-1, h[:-1]]
        m10 = sel & (h == 10)
        tot["h10"] += int(m10.sum())
        tot["h10_prev_not_0900"] += int((m10 & ~((prev_h == 9) & (prev_day == day))).sum())
        tp = (df.high + df.low + df.close) / 3
        vw = (tp * df.volume).groupby(day).cumsum() / df.volume.groupby(day).cumsum()
        tot["h10_prevvw_nan"] += int((m10 & np.r_[True, vw.isna().to_numpy()[:-1]]).sum())
        pp = lib.prior_period(df, "D")
        nan = pp["high"].isna().to_numpy()
        tot["pdh_nan_bars"] += int((sel & nan).sum())
        wd = loc.weekday
        tot["mon_or_post_holiday_bars"] += int((sel & (wd == 0)).sum())
        for hh, g in pd.Series(1, index=loc).groupby(h):
            clock[int(hh)] = clock.get(int(hh), 0) + int(g.sum())
    res[window] = {**tot, "bars_by_hour_all_A_stocks": clock}
    print(window, {k: v for k, v in tot.items()}, flush=True)

# DIAGNOSTIC: prior_period with the previous TRADING session instead of the previous calendar day
orig = lib.prior_period


def fixed(df, period="D"):
    if period.upper() != "D":
        return orig(df, period)
    day = w.local_day(df.index)
    g = pd.DataFrame({"high": df["high"].to_numpy(), "low": df["low"].to_numpy(), "close": df["close"].to_numpy()}, index=day)
    agg = g.groupby(level=0).agg({"high": "max", "low": "min", "close": "last"}).shift(1)
    out = agg.reindex(day)
    out.index = df.index
    return out


def run_set(window: str, strat: str) -> dict:
    U = pickle.load(open(w.OUT / "universe.pkl", "rb"))[window]
    codes = list(U["top60"].columns[U["top60"].any()])
    spec = w.spec_of(strat)
    rs, sigs = [], 0
    for c in codes:
        df = w.bars(window, c)
        if len(df) < w.batch.MIN_BARS:
            continue
        mem = w.member_mask(df, U["top60"][c])
        ss, _ = w.stock_run_spec(spec, df, c)
        sig = w.base_signals(ss, df)
        sigs += int((sig["long_entry"].to_numpy(bool) & mem).sum())
        t = w.run_gated(ss, df, c, sig, mem)
        rs += list(t["r"]) if len(t) else []
    r = np.array(rs, float)
    return {"signals": sigs, "n": len(r), "mean_r": round(float(r.mean()), 3) if len(r) else None,
            "pf": round(float(r[r > 0].sum() / -r[r <= 0].sum()), 2) if (r <= 0).any() else None}


diag = {}
for window in ("replay", "design"):
    for strat in ("prior-day-high-break", "sweep-reclaim", "gap-down-reversal"):
        lib.prior_period = orig
        a = run_set(window, strat)
        lib.prior_period = fixed
        b = run_set(window, strat)
        lib.prior_period = orig
        diag[f"{window}/{strat}"] = {"as_is": a, "prior_session_fix": b}
        print(window, strat, a, b, flush=True)
res["monday_fix_diagnostic"] = diag
json.dump(res, open(w.OUT / "quirks.json", "w"), indent=1)
