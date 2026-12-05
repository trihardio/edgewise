"""Crypto round 4, part B (B3, B5): weekly rules that rank every point-in-time coin. Design data only (before 2025).

Protocol: vault/30-Research/2026-11-30 Crypto strategies round 4, fewer stop-outs.md. Outcomes, costs and actual funding
come from crypto_round4_model.outcomes: a 3 ATR (daily) stop, no target, out after 7 days. The control is the mean
result of the same side on the same coin in the same month, entered at every 00:00 UTC in it.

  .venv/bin/python scripts/research/crypto_round4_weekly.py
"""

from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crypto_round4 as r4
import crypto_round4_model as m

SHAPE = {"tf": "1D", "every": 24, "stop": 3.0, "target": 99.0, "hold": 168}
SPLIT = pd.Timestamp("2023-01-01", tz="UTC")


def coin(args: tuple[str, list[str]]) -> pd.DataFrame | None:
    sym, months = args
    df = m.hourly(sym)
    if df is None:
        return None
    a = m.atr(df, "1D").to_numpy(float)
    paid, _ = r4.funding_hourly(sym, df.index)
    close = df.index + pd.Timedelta("1h")
    nxt = np.append(df["open"].to_numpy(float)[1:], np.nan)
    dist = SHAPE["stop"] * a
    ok = (close.hour == 0) & close.strftime("%Y-%m").isin(months) & (close <= r4.HOLD - pd.Timedelta(hours=SHAPE["hold"]))
    ok &= np.isfinite(nxt) & np.isfinite(dist) & (dist > 0) & (dist < 0.9 * nxt)
    at = np.flatnonzero(ok)
    if not len(at):
        return None
    c = df["close"]
    out = pd.DataFrame(m.outcomes(df, at, dist[at], SHAPE, m.slip(sym), paid))
    out["mom"] = (c.shift(24) / c.shift(24 * 31) - 1).to_numpy()[at]
    out["fund7"] = pd.Series(paid).rolling(168, min_periods=168).sum().to_numpy()[at]
    out["time"], out["coin"] = close[at], sym
    return out


def report(name: str, x: pd.DataFrame, side: str, base: pd.DataFrame) -> dict[str, Any]:
    p = pd.DataFrame({"time": x["time"], "coin": x["coin"], "r": x[side], "r2": x[f"{side}_x2"], "stop": x[f"{side}_stop"]})
    years = (r4.HOLD - pd.Timestamp("2020-01-01", tz="UTC")).days / 365.25
    out = m.stats(p, years)
    key = [p["coin"], p["time"].dt.strftime("%Y-%m")]
    ctrl = base.groupby([base["coin"], base["time"].dt.strftime("%Y-%m")])[side].mean()
    same = ctrl.reindex(pd.MultiIndex.from_arrays(key)).to_numpy(float)
    out["above_control"] = round(float(np.nanmean(p["r"].to_numpy(float) - same)), 3)
    out["halves"] = [round(float(h["r"].mean()), 3) if len(h) else None for h in (p[p["time"] < SPLIT], p[p["time"] >= SPLIT])]
    out["by_year"] = {int(y): [round(float(g["r"].mean()), 3), len(g)] for y, g in p.groupby(p["time"].dt.year)}
    print(f"{name}: {json.dumps(out)}", flush=True)
    return out


def main() -> None:
    with ProcessPoolExecutor(3) as ex:
        parts = [p for p in ex.map(coin, sorted(r4.coins("2025").items()), chunksize=4) if p is not None]
    p = pd.concat(parts, ignore_index=True)
    btc = m.hourly("BTCUSDT")
    assert btc is not None
    above = btc["close"] > btc["close"].rolling(4800, min_periods=4800).mean()  # 4,800 hours = 200 days
    known = btc["close"].rolling(4800, min_periods=4800).count() >= 4800
    above.index = known.index = btc.index + pd.Timedelta("1h")
    p["bull"], p["known"] = p["time"].map(above), p["time"].map(known).fillna(False).astype(bool)
    w = p[(p["time"].dt.dayofweek == 0) & p["known"]].copy()
    bull = w["bull"].astype(bool)
    w["mom_rank"] = w.groupby("time")["mom"].rank(pct=True)
    w["fund_rank"] = w.groupby("time")["fund7"].rank(pct=True)
    print(f"{len(p)} coin-days, {w['time'].nunique()} Mondays ({int((~w.groupby('time')['bull'].first().astype(bool)).sum())} bear)")
    res = {
        "B3 weak coins short": report("B3 weak coins short", w[~bull & (w["mom_rank"] <= 0.2)], "short", p),
        "B5 high funding short": report("B5 high funding short", w[~bull & (w["fund_rank"] > 2 / 3)], "short", p),
        "B5 low funding long": report("B5 low funding long", w[bull & (w["fund_rank"] <= 1 / 3)], "long", p),
        "reference: every coin short in a bear week": report("reference: every coin short, bear", w[~bull], "short", p),
        "reference: every coin long in a bull week": report("reference: every coin long, bull", w[bull], "long", p),
    }
    m.OUT.mkdir(parents=True, exist_ok=True)
    (m.OUT / "weekly.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
