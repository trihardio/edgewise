"""Early exits on the IDX bot's strategy trades (PREREG.md, "IDX strategy trades").

Usage: idx_trades.py <design|test>
Trades: the saved out-of-sample trades of batch jobs 00d4c3698ecf (52w v10) and c8c83c5493ce (52w Alt v4); design =
entries 2021-2024, test = entries 2025-2026 (one look, after verdict_idx_design.json is frozen). Daily bars from
load_ohlcv (Yahoo, the batch's own source), IHSG = IDX:COMPOSITE. A rule decided on a close exits at the next session's
open, slipped, only when that open is no later than the trade's own exit. R is recomputed both ways with the engine's
formula (engine.close_pos): ((exit - entry) - entry x buy fee - exit x sell fee) / (entry - stop).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyse import OUT, design_pass, score

from edgewise.backtest import batch
from edgewise.data.market import load_ohlcv
from edgewise.forwardtest import broker
from edgewise.forwardtest.early import EMA, Tracker

JOBS = {"00d4c3698ecf": "idx-52w-high-hold-v10", "c8c83c5493ce": "idx-52w-high-hold-alt-v4"}
VERS = {"B3": {"stale": {"bars": 10, "min_r": 0.0}}, "B4": {"stale": {"bars": 20, "min_r": 0.5}},
        "C3": {"giveback": {"at_r": 2.0, "to_r": 0.5}}, "C4": {"giveback": {"at_r": 1.0, "to_r": 0.0}},
        "E2": {"regime": {}}, "F3": {"fade": {"after_r": 1.0, "closes": 3}}}
IHSG = "IDX:COMPOSITE"


def r_of(e: float, x: float, stop: float, c, k: float) -> float:
    """The engine's R for an exit fill `x` (k x costs). `e` and `x` are the 1x fills: k x slippage re-prices them."""
    s = c.slippage_bps / 1e4
    e2, x2 = e / (1 + s) * (1 + k * s), x / (1 - s) * (1 - k * s)
    return ((x2 - e2) - e2 * k * c.buy_fee_pct / 100 - x2 * k * c.sell_fee_pct / 100) / (e - stop)


def main() -> None:
    part = sys.argv[1]
    assert part in ("design", "test")
    if part == "test":
        assert (OUT / "verdict_idx_design.json").exists(), "the test is read only after the design verdict is frozen"
    trades = [t | {"job": j} for j in JOBS for t in batch.get_trades(j)["trades"]]
    yr = lambda t: pd.Timestamp(t["entry_time"], unit="s", tz="UTC").year
    trades = [t for t in trades if (yr(t) <= 2024) == (part == "design")]
    ih = load_ohlcv(IHSG, "1d", "2019-01-01")
    ihs = pd.DataFrame({"c": ih["close"], "e": ih["close"].ewm(span=EMA, adjust=False).mean()})
    ihs.index = ihs.index.normalize()
    rows, bars = [], {}
    for t in trades:
        sym = t["symbol"]
        if sym not in bars:
            bars[sym] = load_ohlcv(sym, "1d", "2020-06-01")
        df = bars[sym]
        c = broker.costs(sym, "idx")
        ts = df.index.as_unit("s").asi8
        i0 = int(np.searchsorted(ts, t["entry_time"]))
        if i0 >= len(ts) or ts[i0] != t["entry_time"]:
            rows.append({"symbol": sym, "entry_time": t["entry_time"], "error": "entry bar not found"})
            continue
        e, stop, x = float(t["entry"]), float(t["stop"]), float(t["exit"])
        b1 = r_of(e, x, stop, c, 1)
        row = {"symbol": sym, "job": t["job"], "side": t["side"], "fill_ts": t["entry_time"], "year": yr(t),
               "stored_r": t["r"], "base_r1": b1, "base_r2": r_of(e, x, stop, c, 2), "base_x": t["exit_time"],
               "reason": t["reason"]}
        ref = ihs.reindex(df.index.normalize())
        for v, ru in VERS.items():
            tr = Tracker(t["side"], e, e - stop, ru, "1d", None, True, ref="IHSG")
            r1, r2, xt, fired = b1, row["base_r2"], t["exit_time"], False
            for i in range(i0, len(ts) - 1):
                if ts[i + 1] > t["exit_time"]:
                    break
                bb = (float(ref["c"].iloc[i]), float(ref["e"].iloc[i])) if "regime" in ru and np.isfinite(ref["c"].iloc[i]) else None
                if tr.bar(float(df["high"].iloc[i]), float(df["low"].iloc[i]), float(df["close"].iloc[i]), bb):
                    px = float(df["open"].iloc[i + 1]) * (1 - c.slippage_bps / 1e4)
                    r1, r2, xt, fired = r_of(e, px, stop, c, 1), r_of(e, px, stop, c, 2), int(ts[i + 1]), True
                    break
            row |= {f"{v}_r1": r1, f"{v}_r2": r2, f"{v}_x": xt, f"{v}_f": fired}
        rows.append(row)
    d = pd.DataFrame(rows)
    bad = d["error"].notna().sum() if "error" in d else 0
    d = d[d.get("error", pd.Series(index=d.index, dtype=object)).isna()].copy()
    match = float((abs(d["base_r1"] - d["stored_r"]) <= 0.02).mean())
    # the stored R is the baseline; each rule moves it by its own recomputed difference
    for v in VERS:
        d[f"{v}_r1"] = d["stored_r"] + d[f"{v}_r1"] - d["base_r1"]
    d["base_r1"] = d["stored_r"]
    d["day"] = d["fill_ts"] // 86400
    d["half"] = d["year"].astype(str)
    d.to_parquet(OUT / f"idx_{part}.parquet")
    yrs = max((d["fill_ts"].max() - d["fill_ts"].min()) / (365.25 * 86400), 1e-9)
    head = {"part": part, "trades": len(d), "unreadable": int(bad), "base_match_0.02R": round(match, 3),
            "years": round(yrs, 2)}
    if part == "design":
        res = []
        for v in VERS:
            s = score(d, v, yrs)
            f = design_pass(s)
            f = [x for x in f if x != "P3"] + (["P3"] if sum(y > 0 for y in s["by_year"].values()) < 3 else [])
            s["fails"] = f
            res.append(s)
        passed = [s for s in res if not s["fails"]]
        best = max(passed, key=lambda s: s["dr1"], default=None)
        out = head | {"passed": [s["version"] for s in passed], "candidate": best and best["version"], "versions": res}
        (OUT / "verdict_idx_design.json").write_text(json.dumps(out, indent=1))
        print(json.dumps(head | {"passed": out["passed"], "candidate": out["candidate"]}))
        for s in res:
            print(s["version"], s["dr1"], s["dr2"], s["ci"], s["by_year"], s["fired"], s["fails"])
    else:
        v = json.loads((OUT / "verdict_idx_design.json").read_text())["candidate"]
        assert v
        s = score(d, v, yrs)
        s["fails"] = [f for f, ok in (("H1", s["dr1"] > 0 and s["dr2"] > 0), ("H2", s["ci"][0] > 0)) if not ok]
        (OUT / "test_idx.json").write_text(json.dumps(head | s, indent=1))
        print(json.dumps(head | s))


if __name__ == "__main__":
    main()
