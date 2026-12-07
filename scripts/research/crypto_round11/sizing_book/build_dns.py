"""Delisting Notice Short (round 10 event short, `pooled-72h-stop`) trade lists with daily marks.

  .venv/bin/python -I scripts/research/crypto_round11/sizing_book/build_dns.py

R, 2x R, funding and exits are round 10's stored values (`design_trades.csv` version pooled-72h-stop, 59 trades;
`holdout_trades.csv`, 182 trades). This script adds what the account needs: the entry time (exit minus held hours,
checked against the bars), the entry price, daily marks from round 10's own 1h perp bars, open notional, the stop
overshoot of gap fills and the hourly close path. Each trade's stored gross move is re-derived from the bars (asserted).
Writes OUT/dns_trades.parquet and .csv.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

import importlib.util  # noqa: E402

_spec = importlib.util.spec_from_file_location("r10_event_lib", lib.RESEARCH / "crypto_round10" / "event_shorts" / "lib.py")
r10 = importlib.util.module_from_spec(_spec)   # round 10's event_shorts/lib.py, loaded by path (name clash with ours)
_spec.loader.exec_module(r10)
SLIP, FEE = 0.003, 0.0005
H = pd.Timedelta(hours=1)


def main() -> None:
    d = pd.read_csv(lib.R10E / "design_trades.csv")
    d = d[d["version"] == "pooled-72h-stop"].drop(columns=["version"]).assign(sample="design")
    hld = pd.read_csv(lib.R10E / "holdout_trades.csv").assign(sample="holdout")
    assert len(d) == 59 and len(hld) == 182
    t = pd.concat([d, hld], ignore_index=True)
    for c in ("t", "day", "exit"):
        t[c] = pd.to_datetime(t[c], utc=True, format="ISO8601")
    t["entry_time"] = t["exit"] - pd.to_timedelta(t["held_h"], unit="h")
    rows, checks = [], {"gross_max_abs_diff": 0.0}
    cache: dict = {}
    for x in t.itertuples():
        key = (x.sym, x.sample)
        if key not in cache:
            cache[key] = r10.load_bars(x.sym, holdout=x.sample == "holdout")
        b = cache[key]
        i0 = b.index.get_loc(x.entry_time)
        o0 = float(b["open"].iloc[i0])
        ent = o0 * (1 - SLIP)
        stop_px = o0 * (1 + x.risk)                     # risk = 2 ATR / o0
        if x.reason in ("stop",):
            j = b.index.get_loc(x.exit)
            px = stop_px
        elif x.reason == "stop_gap":
            j = b.index.get_loc(x.exit)
            px = float(b["open"].iloc[j])
        else:                                           # time / halted / data_end: close of the last bar
            j = b.index.get_loc(x.exit - H)
            px = float(b["close"].iloc[j])
        gross = 1 - px * (1 + SLIP) / ent
        checks["gross_max_abs_diff"] = max(checks["gross_max_abs_diff"], abs(gross - x.gross))
        # the exit bar on the daily grid: a stop fills inside its bar, a time exit at its bar's close
        exit_day = (x.exit if x.reason.startswith("stop") else x.exit - H).floor("D")
        entry_day = x.entry_time.floor("D")
        seg = b.iloc[i0:j + 1]
        marks, notl = [], []
        for day in pd.date_range(entry_day, exit_day - pd.Timedelta(days=1), freq="D"):
            p = float(seg.loc[seg.index < day + pd.Timedelta(days=1), "close"].iloc[-1])
            marks.append((1 - p / ent - FEE) / x.risk)
            notl.append(p / o0)
        marks.append(x.R)
        notl.append(0.0)
        over = (px - stop_px) / stop_px if x.reason == "stop_gap" else 0.0
        rows.append({"sample": x.sample, "coin": x.sym, "types": x.types, "delisting_only": x.types != "tag",
                     "notice_time": x.t, "notice_day": x.day, "entry_time": x.entry_time, "exit_time": x.exit,
                     "entry_day": entry_day, "exit_day": exit_day, "entry": ent, "stop_pct": float(x.risk),
                     "r": float(x.R), "r_2x": float(x.R2), "net_pct": 100 * float(x.ret), "fund_pct": 100 * float(x.fund),
                     "fund_r": float(x.fund) / float(x.risk), "reason": x.reason, "held_h": float(x.held_h),
                     "overshoot": over, "marks": marks, "notl": notl,
                     "hourly_close": seg["close"].to_numpy(float).tolist(), "first_hour": seg.index[0]})
    out = pd.DataFrame(rows)
    assert checks["gross_max_abs_diff"] < 1e-9, checks
    assert (out["exit_day"] >= out["entry_day"]).all()
    # the stored "2x" R for a trade with paid funding: funding paid is already doubled there (round 10 convention)
    checks |= {"trades": {s: int((out["sample"] == s).sum()) for s in ("design", "holdout")},
               "mean_r": {s: round(float(out.loc[out["sample"] == s, "r"].mean()), 4) for s in ("design", "holdout")},
               "win_pct": {s: round(100 * float((out.loc[out["sample"] == s, "r"] > 0).mean()), 1) for s in ("design", "holdout")},
               "delisting_only_trades": {s: int(out.loc[out["sample"] == s, "delisting_only"].sum()) for s in ("design", "holdout")},
               "gap_fills": int((out["reason"] == "stop_gap").sum()), "max_overshoot": round(float(out["overshoot"].max()), 4)}
    out.to_parquet(lib.OUT / "dns_trades.parquet")
    out.drop(columns=["marks", "notl", "hourly_close"]).to_csv(lib.OUT / "dns_trades.csv", index=False)
    (lib.OUT / "dns_build.json").write_text(json.dumps(checks, indent=1))
    print(json.dumps(checks))


if __name__ == "__main__":
    main()
