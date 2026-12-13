"""Prove the walker (BRIEF method 9).
(1) lib.walk market entries against scripts/research/crypto_round13/lib.walk (itself reconciled to the engine in
    round 13) on 400 random BTC and ETH plans, 1m bars, funding on.
(2) lib.walk against the official engine (src/edgewise/backtest/engine.py) exactly as round 13 did: BTCUSDT perp 1h
    bars built from the 1m cache, 2024, the engine's own entries, stop distance and 6-bar time stop, funding off.
(3) The limit and stop entry paths on hand-made bars with known answers.
Writes out/reconcile.json.  ../../../../.venv/bin/python reconcile.py
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

import lib

R13DIR = lib.ROOT / "scripts" / "research" / "crypto_round13"
sys.path.insert(0, str(lib.ROOT / "src"))
import importlib.util  # noqa: E402

_spec = importlib.util.spec_from_file_location("r13lib", R13DIR / "lib.py")
r13 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r13)
from edgewise.backtest import engine  # noqa: E402
from edgewise.strategies.spec import load_spec  # noqa: E402

out = {}
# (1)
rng = np.random.default_rng(1)
rows = []
for sym in lib.SYMS:
    mine, old = lib.Sym(sym), r13.Bars(sym)
    a = lib.tmin(pd.DatetimeIndex([pd.Timestamp("2020-02-01", tz="UTC")]))[0]
    b = lib.tmin(pd.DatetimeIndex([pd.Timestamp("2026-11-30", tz="UTC")]))[0]
    for _ in range(200):
        D = int(rng.integers(a, b) // 5 * 5)
        side = int(rng.choice([-1, 1]))
        S = float(rng.uniform(0.003, 0.012))
        hold = int(rng.choice([60, 240, 480]))
        w1 = lib.walk(mine, D, side, "mkt", np.nan, 0, S, 2.0, hold)
        w2 = r13.walk(old, D + lib.LAT, D + lib.LAT + hold, side, S)
        if w1 is None or w2 is None:
            continue
        rows.append({"sym": sym, "R_mine": w1["R"], "R_r13": w2["R"], "why_mine": w1["why"], "why_r13": w2["why"],
                     "fund_mine": w1["fund"], "fund_r13": w2["fund"]})
d = pd.DataFrame(rows)
out["vs_round13_walk"] = {"compared": int(len(d)), "max_abs_gap_R": float((d.R_mine - d.R_r13).abs().max()),
                          "same_exit_reason": float((d.why_mine == d.why_r13).mean()),
                          "meanR_mine": float(d.R_mine.mean()), "meanR_r13": float(d.R_r13.mean())}
# (2)
m1 = pd.read_parquet(lib.R13 / "perp_1m" / "BTCUSDT.parquet")
m1 = m1[(m1.index >= "2024-01-01") & (m1.index < "2025-01-01")]
h1 = m1[["open", "high", "low", "close", "volume"]].resample("1h").agg(
    {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}).dropna()
sp = load_spec(R13DIR / "specs" / "reconcile-btc-1h.yaml")
res = engine.run(sp, h1, "BINANCE:BTCUSDT.P", costs=engine.Costs(0.05, 0.05, 2.0, 0.0, 1e-12))
fake = object.__new__(lib.Sym)
fake.sym, fake.tick = "BTCUSDT", 0.1
fake.t = lib.tmin(h1.index)
fake.o, fake.h, fake.l, fake.c = (h1[k].to_numpy(float) for k in ("open", "high", "low", "close"))
fake.f_t, fake.f_v = np.array([], dtype="int64"), np.array([], float)
rows = []
for x in res.trades.itertuples():
    side = 1 if x.side == "long" else -1
    m_in = int(lib.tmin(pd.DatetimeIndex([pd.Timestamp(x.entry_time)]))[0])
    S = abs(x.entry - x.stop) / x.entry
    w = lib.walk(fake, m_in - lib.LAT, side, "mkt", np.nan, 0, S, 2.0, 6 * 60)
    if w is None:
        continue
    rows.append({"engine_R": x.r, "mine_R": w["R"], "engine_reason": x.reason, "mine_why": w["why"]})
d = pd.DataFrame(rows)
out["vs_engine_1h_2024"] = {"trades": int(len(res.trades)), "compared": int(len(d)),
                            "engine_meanR": float(d.engine_R.mean()), "mine_meanR": float(d.mine_R.mean()),
                            "max_abs_gap": float((d.engine_R - d.mine_R).abs().max()),
                            "share_gap_lt_0.01R": float(((d.engine_R - d.mine_R).abs() < 0.01).mean())}
# (3) hand-made bars: long limit at 99.0 (tick 0.1), stop entry at 101.0
toy = object.__new__(lib.Sym)
toy.sym, toy.tick = "TOY", 0.1
toy.t = np.arange(0, 20, dtype="int64")
toy.o = np.array([100, 100, 99.5, 99.2, 99.1, 100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114.0])
toy.h = toy.o + 0.5
toy.l = toy.o - 0.15
toy.c = toy.o
toy.f_t, toy.f_v = np.array([], dtype="int64"), np.array([], float)
w_lim_touch = lib.walk(toy, 0, 1, "lim", 99.0, 10, 0.02, 2.0, 15)      # low 98.95 > 99.0 - 0.1: no fill-through
w_lim_fill = lib.walk(toy, 0, 1, "lim", 99.1, 10, 0.02, 2.0, 15)       # bar 4 low 98.95 <= 99.0: fills at 99.1
w_stp = lib.walk(toy, 0, 1, "stp", 101.0, 10, 0.02, 2.0, 12)           # bar 5 high 100.5 < 101; bar 6 opens 101
out["toy"] = {"limit_touch_only_filled": w_lim_touch["filled"],
              "limit_fill_entry": w_lim_fill.get("entry"), "limit_fill_min": w_lim_fill.get("fill_min"),
              "limit_fee": w_lim_fill.get("fees"),
              "stop_entry_price": w_stp.get("entry"), "stop_fill_min": w_stp.get("fill_min"), "stop_why": w_stp.get("why")}
assert w_lim_touch["filled"] is False
assert w_lim_fill["fill_min"] == 4 and abs(w_lim_fill["entry"] - 99.1) < 1e-9
assert w_stp["fill_min"] == 6 and abs(w_stp["entry"] - 101.0 * 1.0002) < 1e-9
(lib.OUT / "reconcile.json").write_text(json.dumps(out, indent=1, default=str))
print(json.dumps(out, default=str)[:1500])
