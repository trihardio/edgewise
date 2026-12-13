"""Method item 5: reconcile the W2 daily simulator (sim.walk_all) with edgewise.backtest.engine.run on F1.1.

Same spot daily bars, same costs (fee 0.05% a side, 10 bps slippage, flat funding 0.01%/8h), BTC from the same spot
archive (the engine's btc() reads it through expr._btc_bars, as round 2 did). For every engine trade, the simulator's R
for the same signal day is compared; the signal days themselves are compared on the bear label + rule (no membership).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import common as C
import fam
import sim
from edgewise.backtest import engine
from edgewise.strategies import expr
from edgewise.strategies.spec import load_spec

_B = {}


def _btc_bars(tf: str, start: str, end: str | None) -> pd.DataFrame:
    if tf not in _B:
        b = pd.read_parquet(C.BV / f"spot_{tf}" / "BTCUSDT.parquet")[["open", "high", "low", "close", "volume"]]
        b.attrs["symbol"] = "BINANCE:BTCUSDT"
        _B[tf] = b
    b = _B[tf]
    b = b[b.index >= pd.Timestamp(start, tz="UTC")]
    return b[b.index < pd.Timestamp(end, tz="UTC")] if end else b


expr._btc_bars = _btc_bars


CASES = {"F1.1": ("w2-f1-1-reconcile.yaml", -1, "A", 2, 10, None),
         "F2.7 (no rank filter)": ("w2-f2-7-reconcile.yaml", 1, "C", None, 7, "sma10")}


def rule(d: pd.DataFrame, name: str) -> np.ndarray:
    bear = d["lab"] == "bear"
    if name == "F1.1":
        return ((d["close"] < d["sma50"]) & (d["sma20"] < d["sma50"]) & (d["high"] >= d["sma20"]) &
                (d["close"] < d["sma20"]) & (d["close"] < d["open"]) & bear).to_numpy()
    return (bear & (d["b_r3"] <= -0.10) & (d["r7"] <= -0.20)).to_numpy()


def main() -> None:
    out = []
    for name, case in CASES.items():
        out.append(one(name, *case))
    (C.OUT / "reconcile.md").write_text("\n\n".join(out) + "\n")


def one(name, file, side, dk, k, H, xk) -> str:
    spec = load_spec(str(C.HERE / "specs" / file))
    costs = engine.Costs(0.05, 0.05, 10.0, 0.0, 0.01)
    coins = sim.build()
    btc = sim.btc_frame(coins)
    bear_days = {s: int(((v["d"]["member"]) & (v["d"].index.isin(btc.index[btc.lab == "bear"]))).sum())
                 for s, v in coins.items() if s not in ("BTCUSDT", "ETHUSDT")}
    pick = sorted(bear_days, key=bear_days.get, reverse=True)[:30]
    rows, sig_eng, sig_sim = [], 0, 0
    for sym in pick:
        v = coins[sym]
        d = v["d"].join(btc, how="left")
        d["lab"] = d["lab"].fillna("none")
        dist = fam.dist_of(d, dk)
        r_sim, x_sim = sim.walk_all(d, None, v["slip"], side, dist, k, H, fam.xr_of(d, xk))
        f1 = rule(d, name)
        for s in np.unique(d["seg"]):
            seg = d[d["seg"] == s][["open", "high", "low", "close", "volume"]].copy()
            seg.attrs["symbol"] = f"BINANCE:{sym}"
            res = engine.run(spec, seg, f"BINANCE:{sym}", costs=costs)
            if res.trades.empty:
                continue
            for _, t in res.trades.iterrows():
                e = d.index.get_loc(t["entry_time"])
                ts = e - 1
                sig_eng += 1
                sig_sim += bool(f1[ts])
                rows.append({"coin": sym, "entry": t["entry_time"], "r_eng": t["r"], "r_sim": r_sim[ts],
                             "x_eng": t["exit_time"], "x_sim": d.index[x_sim[ts]] if x_sim[ts] >= 0 else None,
                             "why": t["reason"], "sim_signal": bool(f1[ts])})
    r = pd.DataFrame(rows)
    r["diff"] = r["r_sim"] - r["r_eng"]
    same_exit = (r["x_eng"] == r["x_sim"]).mean()
    big = r[r["diff"].abs() > 0.05]
    txt = (f"{name} engine vs simulator on {len(pick)} alts, {len(r)} engine trades (all regimes' bars, the rule's own "
           f"bear filter).\nEngine signal days the simulator's rule also flags: {sig_sim}/{sig_eng}.\n"
           f"Same exit bar: {same_exit:.1%}. Mean R engine {r.r_eng.mean():+.4f}, simulator {r.r_sim.mean():+.4f}; "
           f"mean |diff| {r['diff'].abs().mean():.4f}, max |diff| {r['diff'].abs().max():.4f}; |diff| > 0.05R: {len(big)}.\n"
           "Expected gap: the engine charges flat funding to the exit bar's open on intrabar exits; the simulator to "
           "12:00 of that bar.\n")
    print(txt)
    return txt + "\nLargest gaps:\n" + C.md(big.sort_values("diff", key=abs, ascending=False).head(10))


if __name__ == "__main__":
    main()
