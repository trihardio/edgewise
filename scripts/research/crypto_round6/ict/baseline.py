"""Reproduce ICT v2 / v5 (and v3, v4) with the app's own signal and engine code on perp bars < 2024-07-01.

  .venv/bin/python -I scripts/research/crypto_round6/ict/baseline.py
Training = entries 2020-01 .. 2022-06-30 (frame cut at 2022-07-01); validation not touched here.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data as D  # noqa: E402

from edgewise.backtest import batch, engine  # noqa: E402
from edgewise.strategies import expr  # noqa: E402
from edgewise.strategies.spec import build_signals, load_spec  # noqa: E402

ST = D.ROOT / "strategies"
_BTC: dict[str, pd.DataFrame] = {}


def _btc_bars(tf: str, start: str, end: str | None) -> pd.DataFrame:
    if tf not in _BTC:
        b = D.bars("BTCUSDT", tf)[["open", "high", "low", "close", "volume"]].copy()
        b.attrs["symbol"] = "BINANCE:BTCUSDT.P"
        _BTC[tf] = b
    b = _BTC[tf]
    b = b[b.index >= pd.Timestamp(start, tz="UTC")]
    return b[b.index < pd.Timestamp(end, tz="UTC")] if end else b


expr._btc_bars = _btc_bars


def run(spec_path: str, sym: str, lo: pd.Timestamp, hi: pd.Timestamp, x2: bool = False) -> pd.DataFrame:
    spec = load_spec(spec_path)
    tf = str(spec.timeframe)
    df = D.bars(sym, tf)
    df = df[(df.index >= lo) & (df.index < hi)].copy()
    name = f"BINANCE:{sym}.P"
    df.attrs["symbol"] = name
    per_day = batch.bars_per_day(df, "UTC")
    cap = int(batch.MODES["intraday"]["cap_days"]) * per_day
    soft = int(batch.MODES["intraday"]["soft_days"]) * per_day
    s = batch.stock_spec(spec, "intraday", name, cap, None, soft)
    c = engine.Costs.from_spec(s)
    t = engine.run(s, df, name, costs=c.scaled(2.0) if x2 else c).trades
    return t


def stats(t: pd.DataFrame) -> dict:
    if t.empty:
        return {"n": 0}
    r = t["r"].to_numpy()
    w, l = r[r > 0].sum(), -r[r < 0].sum()
    day = t.groupby(t["entry_time"].dt.date)["r"].mean()
    return {"n": len(t), "days": len(day), "mean_r": round(r.mean(), 4), "win%": round(100 * (r > 0).mean(), 1),
            "pf": round(w / l, 3) if l else np.inf, "t_day": round(day.mean() / (day.std(ddof=1) / np.sqrt(len(day))), 2) if len(day) > 2 else None,
            "stop%": round(100 * (t["reason"].isin(["stop", "stop_gap"])).mean(), 1),
            "tgt%": round(100 * (t["reason"] == "target").mean(), 1), "time%": round(100 * (t["reason"] == "time_stop").mean(), 1),
            "long%": round(100 * (t["side"] == "long").mean(), 1), "stop_pct": round(100 * float(((t["entry"] - t["stop"]).abs() / t["entry"]).median()), 3),
            "pnl_R_sum": round(r.sum(), 1)}


if __name__ == "__main__":
    lo, hi = pd.Timestamp("2020-01-01", tz="UTC"), D.TRAIN_END
    for v in (2, 3, 4, 5):
        p = str(ST / f"ict-sweep-cisd-poi-v{v}.yaml")
        for sym in ("BTCUSDT", "ETHUSDT", "SOLUSDT"):
            for x2 in (False, True):
                t = run(p, sym, lo, hi, x2)
                if not t.empty:
                    t = t[t["entry_time"] >= lo]
                print(f"v{v} {sym} x2={x2}", stats(t), flush=True)
