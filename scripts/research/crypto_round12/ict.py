"""Crypto round 12, F0: the 44 paper trades of ICT Sweep CISD POI against its backtest (descriptive).

The rejected v1 file (data/cache/strategy-trash/ict-sweep-cisd-poi-20261130-023711.yaml): 1h, stop past the swept
extreme, 2.5R target, time stop 48 bars, no partials. The 44 paper trades were opened on 2026-11-29, before D-128 made
paper run each strategy's own exits, so the time stop never ran. This replays each trade on 1m bars from its fill with
its own stop and target, with and without the 48 h time stop, and puts the paper mean next to the backtests.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from fetch import path
from ledger import OUT, load


def replay(x: pd.Series, hours: int | None) -> float | None:
    d = pd.read_parquet(path(x["symbol"], "1m"))
    t = d.index.as_unit("s").asi8
    a = np.searchsorted(t, x["opened"])
    end = x["opened"] + hours * 3600 if hours else np.inf
    sgn = 1 if x["side"] == "long" else -1
    risk = abs(x["entry"] - x["init_stop"])
    fee = x["fees"] / (abs(x["risk_cash"] / risk) * x["entry"]) / 2 if risk else 0  # fee rate a side from the ledger
    j = a
    while j < len(t) and t[j] < end:
        lo, hi = d["low"].iat[j], d["high"].iat[j]
        if (lo <= x["init_stop"]) if sgn > 0 else (hi >= x["init_stop"]):
            px = x["init_stop"]
            break
        if (hi >= x["init_target"]) if sgn > 0 else (lo <= x["init_target"]):
            px = x["init_target"]
            break
        j += 1
    else:
        if j >= len(t):
            return None
        px = d["close"].iat[j - 1]  # time stop: the last close inside the 48 h
    return sgn * (px - x["entry"]) / risk - fee * (x["entry"] + px) / risk


def main() -> None:
    tr, _, _ = load()
    I = tr[tr.strategy == "ICT Sweep CISD POI"].copy()
    I["r_plain"] = [replay(x, None) for _, x in I.iterrows()]
    I["r_tstop48"] = [replay(x, 48) for _, x in I.iterrows()]
    sd = float(I["r"].std(ddof=1))
    out = {"n": len(I), "days": int(I["opened_dt"].dt.date.nunique()), "paper_mean": float(I["r"].mean()),
           "paper_sd": sd, "se_if_independent": sd / np.sqrt(len(I)),
           "replay_no_time_stop_mean": float(I["r_plain"].mean()), "replay_48h_time_stop_mean": float(I["r_tstop48"].mean()),
           "held_past_48h": int(((I["closed"] - I["opened"]) > 48 * 3600).sum()),
           "by_side": I.groupby("side")[["r", "r_plain", "r_tstop48"]].mean().round(3).to_dict(),
           "by_bot": I.groupby("by_bot")["r"].agg(["size", "mean"]).round(3).to_dict(),
           "backtests": {"lab_IS_binance_top40_spot": -0.20, "lab_v2_IS": -0.09, "round3_perps_2020_2024": -0.125},
           "backtest_source": "vault/30-Research/Crypto research ledger.md rows A08, A25"}
    for k, b in out["backtests"].items():
        out[f"gap_to_{k}_in_se"] = (out["paper_mean"] - b) / out["se_if_independent"]
    (OUT / "ict.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, default=float))


if __name__ == "__main__":
    main()
