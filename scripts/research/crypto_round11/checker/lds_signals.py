"""Checker: every LDS holdout trade's signal against raw spot daily bars (rule: strategies/crypto-listing-decay-short.yaml).
Signal day = the bar before the entry bar; age = days from the coin's first spot daily bar; down day; stop distance =
max(5-day high - close, 5% of close) at the signal day; entry = next open x (1 - 10 bps).
Also flags coins whose spot pair looks like a renamed or redenominated older pair (another spot pair ended within
10 days before this pair's first bar at a price ratio within 2x of 1, 1000 or 1/1000)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
C = ROOT / "data" / "cache" / "binance_vision" / "spot_1d"
SB = ROOT / "data" / "results" / "research" / "crypto_round11" / "sizing_book"
OUT = ROOT / "data" / "results" / "research" / "crypto_round11" / "checker"

T = pd.read_csv(SB / "lds_holdout.csv", parse_dates=["entry_time", "exit_time"])
rows = []
for x in T.itertuples():
    b = pd.read_parquet(C / f"{x.coin}.parquet", columns=["open", "high", "low", "close", "quote_volume"])
    first = b.index[0]
    i = int(b.index.get_loc(x.entry_time))
    s = i - 1
    hi5 = b["high"].iloc[s - 4:s + 1].max()
    cl, pc = b["close"].iloc[s], b["close"].iloc[s - 1]
    dist = max(hi5 - cl, 0.05 * cl)
    rows.append({"coin": x.coin, "entry_time": x.entry_time, "signal_day": b.index[s], "age": (b.index[s] - first).days,
                 "down_day": bool(cl < pc), "consecutive_days": bool((b.index[s] - b.index[s - 1]).days == 1
                                                                      and (b.index[i] - b.index[s]).days == 1),
                 "entry_ok": abs(b["open"].iloc[i] * 0.999 / x.entry - 1) < 1e-9,
                 "dist_ok": abs((x.stop - x.entry) / dist - 1) < 1e-9, "stop_pct_ge_5": (x.stop - x.entry) / x.entry >= 0.05 * cl / x.entry - 1e-12,
                 "halt_flag": x.halt, "first_bar": first})
S = pd.DataFrame(rows)
S["age_ok"] = S["age"].between(10, 24)

# rename / redenomination heuristic over the local spot list
ends = {}
for f in C.glob("*.parquet"):
    d = pd.read_parquet(f, columns=["open", "close", "quote_volume"])
    d = d[d["quote_volume"] > 0]
    if len(d):
        ends[f.stem] = (d.index[0], d.index[-1], float(d["open"].iloc[0]), float(d["close"].iloc[-1]))
ren = {}
for coin in S["coin"].unique():
    f0, _, o0, _ = ends[coin]
    for other, (_, l1, _, c1) in ends.items():
        if other == coin or not (pd.Timedelta(0) <= f0 - l1 <= pd.Timedelta(days=10)):
            continue
        ratio = o0 / c1
        if any(0.5 <= ratio / k <= 2 for k in (1, 1000, 0.001)):
            ren.setdefault(coin, []).append(f"{other} ended {l1.date()} ratio {ratio:.3g}")
S["rename_suspect"] = S["coin"].map(lambda c: "; ".join(ren.get(c, [])))
S.to_csv(OUT / "lds_signals.csv", index=False)
sus = S[S["rename_suspect"] != ""]
res = {"trades": len(S), "age_in_10_24": int(S["age_ok"].sum()), "down_day": int(S["down_day"].sum()),
       "entry_is_next_open_x0.999": int(S["entry_ok"].sum()), "stop_distance_matches_rule": int(S["dist_ok"].sum()),
       "consecutive_bars": int(S["consecutive_days"].sum()), "halt_flag_trades": int(S["halt_flag"].sum()),
       "age_fail_rows": S.loc[~S["age_ok"], ["coin", "signal_day", "age", "halt_flag"]].astype(str).values.tolist()[:12],
       "rename_suspect_trades": len(sus), "rename_suspect_coins": {c: ren[c] for c in sorted(ren)}}
(OUT / "lds_signals.json").write_text(json.dumps(res, indent=1, default=str))
print(json.dumps(res, default=str)[:3000])
