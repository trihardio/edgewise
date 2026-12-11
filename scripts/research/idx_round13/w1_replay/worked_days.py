"""Part A step 2: one worked signal day per strategy family, replay window (6-bar clock), with an independent
recomputation of each session-clock quantity from the raw bars. -> OUT/worked_days.txt"""
from __future__ import annotations

import numpy as np
import pandas as pd

import w1_common as w

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 30)
lines: list[str] = []


def P(*a):
    lines.append(" ".join(str(x) for x in a))


t = pd.read_pickle(w.OUT / "trades_replay.pkl")
t = t[(t.uni == "A") & (t.k == 1.0) & ~t.jump_span]
checks: list[tuple[str, bool]] = []

for strat in w.STRATS:
    r = t[t.strat == strat].sort_values("sig_time")
    if r.empty:
        P(f"\n=== {strat}: no replay trade in universe A"); continue
    r = r.iloc[len(r) // 3]  # a trade from the first third of the list: not the very first, not the last
    code = r.code
    df = w.bars("replay", code)
    spec = w.spec_of(strat)
    ss, _ = w.stock_run_spec(spec, df, code)
    sig = w.base_signals(ss, df)
    loc = df.index.tz_convert(w.TZ)
    day = loc.normalize()
    sday = r.sig_time.tz_convert(w.TZ).normalize()
    m = day == sday
    cols = ["open", "high", "low", "close", "volume"]
    v = sig.loc[m, cols].copy()
    v.index = loc[m].strftime("%a %H:%M")
    P(f"\n=== {strat}  {code}  signal bar {r.sig_time.tz_convert(w.TZ):%Y-%m-%d %H:%M}  entry {pd.Timestamp(r.entry_time).tz_convert(w.TZ):%Y-%m-%d %H:%M} @ {r.entry:.0f}  exit {pd.Timestamp(r.exit_time).tz_convert(w.TZ):%Y-%m-%d %H:%M} R {r.r:+.2f} ({r.reason})")
    ind = list(spec.indicators)
    for c in ind:
        v[c] = sig.loc[m, c].to_numpy()
    for k in range(len(spec.long.rules)):
        v[f"r{k}"] = sig.loc[m, f"long_rule::{k}"].to_numpy().astype(int)
    v["score"] = sig.loc[m, "long_score"].to_numpy()
    v["entry"] = sig.loc[m, "long_entry"].to_numpy().astype(int)
    P(v.round(3).to_string())
    P("rules:", {f"r{k}": x for k, x in enumerate(spec.long.rules)})
    # independent recomputation
    g = df.groupby(day)
    if strat == "vwap-reclaim":
        tp = (df.high + df.low + df.close) / 3
        pv = (tp * df.volume).groupby(day).cumsum() / df.volume.groupby(day).cumsum()
        ok = np.allclose(pv[m].to_numpy(), sig.loc[m, "vw"].to_numpy(), equal_nan=True)
        P("check vwap resets each Jakarta day and ignores zero-volume bars:", ok); checks.append((strat + " vwap", ok))
    if strat in ("prior-day-high-break", "sweep-reclaim", "gap-down-reversal"):
        prev_days = sorted(set(day[day < sday.tz_localize(None) if False else day < sday]))
        pdn = prev_days[-1] if prev_days else None
        hi, lo, cl = (g["high"].max().get(pdn), g["low"].min().get(pdn), g["close"].last().get(pdn)) if pdn is not None else (None,) * 3
        col = {"prior-day-high-break": ("y_high", hi), "sweep-reclaim": ("y_low", lo), "gap-down-reversal": None}[strat]
        if col:
            f = float(sig.loc[m, col[0]].iloc[-1])
            ok = bool(np.isclose(f, col[1])) if np.isfinite(f) else False
            P(f"check prior session ({pdn:%a %Y-%m-%d}) {'high' if strat.startswith('prior') else 'low'} by hand {col[1]} vs DSL {f}:", ok)
        else:
            f = float(sig.loc[m, "gap_pct"].iloc[1]); op = float(df.loc[m, "open"].iloc[0])
            by_hand = (op / cl - 1) * 100
            ok = bool(np.isclose(f, by_hand)); P(f"check gap: 09:00 open {op} vs prior close {cl} -> {by_hand:.3f}% vs DSL {f:.3f}%:", ok)
        checks.append((strat + " prior-day level", ok))
    if strat == "opening-range-break":
        dh = df["high"].groupby(day).cummax()
        orh = dh.shift(1)
        ok = np.allclose(orh[m].to_numpy()[1:], sig.loc[m, "or_high"].to_numpy()[1:], equal_nan=True)
        P("check or_high = running day high through the bar before (10:00 bar sees the 09:00 bar only):", ok)
        checks.append((strat + " or_high", ok))
    if strat == "rsi2-snapback":
        d = df["close"].diff(); up = d.clip(lower=0).ewm(alpha=0.5, adjust=False, min_periods=2).mean()
        dn = (-d.clip(upper=0)).ewm(alpha=0.5, adjust=False, min_periods=2).mean()
        by = 100 - 100 / (1 + up / dn)
        ok = np.allclose(by[m].to_numpy(), sig.loc[m, "rsi2"].to_numpy(), equal_nan=True, atol=1e-6)
        P("check RSI(2) over consecutive bars (crosses the overnight gap, no session reset):", ok); checks.append((strat + " rsi2", ok))
    if strat == "squeeze-release":
        c = df["close"]; mid = c.rolling(20).mean(); sd = c.rolling(20).std()
        ok = np.allclose((mid + 2 * sd)[m].to_numpy(), sig.loc[m, "bb_up"].to_numpy(), equal_nan=True)
        P("check Bollinger upper (20 bars, crosses sessions):", ok); checks.append((strat + " bb_up", ok))
P("\nALL CHECKS:", all(o for _, o in checks), checks)
(w.OUT / "worked_days.txt").write_text("\n".join(lines))
print("written", len(lines), "lines; all checks:", all(o for _, o in checks), [(n, o) for n, o in checks if not o])
