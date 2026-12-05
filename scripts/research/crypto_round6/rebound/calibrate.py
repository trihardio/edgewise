"""Calibrate sim.py against the real engine on Crash Rebound v2 (baseline) and a few variants: trade-by-trade."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import sim  # noqa: E402
import engine_check as ec  # noqa: E402

ROOT = lib.ROOT


def v2_signals(P: sim.Panel, z=-2.0, cl=0.4, roc=-20.0, k=3):
    X = P.X
    base = (X["z20"] < z) & (X["cl"] > cl) & (X["roc7"] < roc)
    score = ((X["rvol20"] > 1.5).astype(int) + (X["b_roc7"] < -8) + (X["rsi14"] < 30) + (X["b_up200"] > 0.5) + (X["wick"] > 0.4))
    return np.flatnonzero(base & (score >= k))


def compare(P, spec_path, sig, sd, man, label, tstop=20):
    coins = sorted(set(P.sym))
    t = ec.engine_trades(spec_path, coins)
    one, two = t[~t["x2"]], t[t["x2"]]
    xl = (P.X["close"] >= P.X["sma20"])
    for name, cm, e in (("1x", 1.0, one), ("2x", 2.0, two)):
        r = sim.simulate(P, sig, sd, xl, tstop, man, None, None, cm)
        ft = pd.DataFrame({"sym": P.sym[r["i"]], "entry_time": P.t[r["i"]], "r": r["r"], "k": r["k"]})
        m = ft.merge(e[["symbol", "entry_time", "r", "exit_time"]], left_on=["sym", "entry_time"], right_on=["symbol", "entry_time"], how="outer", suffixes=("_f", "_e"), indicator=True)
        both = m[m["_merge"] == "both"]
        d = (both["r_f"] - both["r_e"]).abs()
        print(f"{label} {name}: engine {len(e)} sim {len(ft)} matched {len(both)} only_engine {(m._merge=='right_only').sum()} only_sim {(m._merge=='left_only').sum()} "
              f"max|dR| {d.max():.2e} mean R engine {e['r'].mean():.4f} sim {ft['r'].mean():.4f}")
        if (m._merge != "both").any():
            print(m[m._merge != "both"].head(6)[["sym","symbol","entry_time","r_f","r_e","_merge"]].to_string())


if __name__ == "__main__":
    P = sim.Panel()
    sd = np.abs(P.X["close"] - P.X["low"] + 0.5 * P.X["atr14"])
    sig = v2_signals(P)
    print("signals", len(sig))
    compare(P, str(ROOT / "strategies" / "crypto-crash-rebound-v2.yaml"), sig, sd,
            {"partials": [{"at_r": 1.5, "pct": 30}], "lock": [{"at_r": 1.5, "to_r": 0.25}, {"at_r": 3, "to_r": 1.5}]}, "v2")
