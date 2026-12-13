"""W4 (round 14): IDX closing-auction markdown. Shared helpers: minute-bar loading per stock, the day structure,
the exit path simulator (copied from round 13 W5 part2.py with the same conventions so the F2 baseline reconciles),
tick/ARA/ARB helpers, the universe, and the closing-print structure (auction volume, post-closing volume).

Clock of the window (2021-11-01..2023-01-06, pandemic hours, source in PREREG.md): continuous trading to 14:49,
pre-closing 14:50-15:00:59, closing print stamped 15:00, post-closing 15:01-15:15 at the closing price.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts" / "research" / "idx_round13"))
import kaggle_bars as kb  # noqa: E402

WORK = HERE / "work"
TZ = "Asia/Jakarta"
CLOSE_MIN, CONT_END = 15 * 60, 14 * 60 + 50
BUY, SELL = 0.15 / 100, 0.25 / 100          # config/markets.yaml idx.fees
VAL_FLOOR, PX_FLOOR = 10e9, 100.0           # as round 13
DESIGN_END = pd.Timestamp("2022-06-30")
EQUITY, RISK_PCT, MAXPOS_PCT = 100e6, 0.25, 20.0   # demo account, paper-route risk, config/risk.yaml max_position_pct


def tick(p: float) -> float:
    return 1.0 if p < 200 else 2.0 if p < 500 else 5.0 if p < 2000 else 10.0 if p < 5000 else 25.0


def floor_tick(p: float) -> float:
    return float(np.floor(p / tick(p) + 1e-9) * tick(p))


def ceil_tick(p: float) -> float:
    return float(np.ceil(p / tick(p) - 1e-9) * tick(p))


def ara_arb(pc: float) -> tuple[float, float]:
    """Auto-rejection levels of the window: ARB 7% for every price (2020-03-09..2023-06-04), ARA 35/25/20%."""
    up = 0.35 if pc <= 200 else 0.25 if pc <= 5000 else 0.20
    return floor_tick(pc * (1 + up)), ceil_tick(pc * 0.93)


def load(code: str) -> dict[str, Any] | None:
    m = kb.minutes(code)
    if m.empty:
        return None
    loc = m.tz_convert(TZ)
    date = loc.index.tz_localize(None).normalize()
    a = {k: loc[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume")}
    a["mod"] = (loc.index.hour * 60 + loc.index.minute).to_numpy()
    days, starts = np.unique(date.to_numpy(), return_index=True)
    a["days"] = pd.DatetimeIndex(days)
    a["bounds"] = np.append(starts, len(date))
    return a


def day(a: dict[str, Any], i: int) -> dict[str, Any]:
    s, e = a["bounds"][i], a["bounds"][i + 1]
    d = {k: a[k][s:e] for k in ("open", "high", "low", "close", "volume", "mod")}
    mod = d["mod"]
    cont = np.nonzero(mod < CONT_END)[0]
    cp = np.nonzero(mod >= CLOSE_MIN)[0]
    d["jc"] = int(cont[-1]) if len(cont) else -1
    d["cpi"] = int(cp[0]) if len(cp) else -1
    gaps = np.nonzero(np.diff(mod[cont]) > 20)[0] if len(cont) > 1 else np.array([], int)
    d["s1_end"] = int(cont[gaps[0]]) if len(gaps) else d["jc"]
    d["s2_start"] = int(cont[gaps[0] + 1]) if len(gaps) else -1
    return d


def locked(d, lo: bool, lvl: float) -> np.ndarray:
    flat = d["high"] == d["low"]
    return flat & ((d["close"] <= lvl + 1e-9) if lo else (d["close"] >= lvl - 1e-9))


def exit_path(segs, fill: float, stop: float, target: float, no_target_first: bool = False, slip_t: int = 1,
              slip_target: int = 0) -> tuple[float, str, bool]:
    """segs = [(day, first idx, last idx inclusive, ARB price)]. Stop first within a minute; a target fills when a
    minute's high is a tick above it, at max(open, target) (minus slip_target ticks in the stress); a stop at
    min(open, stop) - slip; time exit at the last minute's close - slip. A sell is blocked in a minute locked at ARB.
    Returns (exit price, reason, time exit on an ARB-locked minute)."""
    first = True
    for d, j0, j1, arb in segs:
        if j1 < j0:
            continue
        o, h, l, c = (d[k][j0:j1 + 1] for k in ("open", "high", "low", "close"))
        lk = locked(d, True, arb)[j0:j1 + 1]
        sh = (l <= stop) & ~lk
        th = h >= target + tick(target) - 1e-9
        if first and no_target_first:
            th[0] = False
        first = False
        a = int(np.argmax(sh)) if sh.any() else 10**9
        b = int(np.argmax(th)) if th.any() else 10**9
        if a == b == 10**9:
            continue
        if a <= b:
            p = min(o[a], stop)
            return p - slip_t * tick(p), "stop", False
        p = max(o[b], target)
        return p - slip_target * tick(p), "target", False
    d, j0, j1, arb = segs[-1]
    p = d["close"][j1]
    return p - slip_t * tick(p), "time", bool(locked(d, True, arb)[j1])


def pnl_R(fill: float, stop: float, ex: float, fee_k: float = 1.0) -> tuple[float, float]:
    pnl = ex - fill - fee_k * (BUY * fill + SELL * ex)
    return pnl / (fill - stop), 100 * pnl / fill


def day_rows(code: str) -> list[dict]:
    """One row per stock-day: continuous-trading summary and the closing structure."""
    a = load(code)
    if a is None:
        return []
    out = []
    for i in range(len(a["days"])):
        d = day(a, i)
        n = len(d["mod"])
        rec = {"code": code, "date": a["days"][i], "n_min": n, "value": float((d["close"] * d["volume"]).sum()),
               "vol": float(d["volume"].sum()), "jc": d["jc"], "cpi": d["cpi"]}
        if d["jc"] >= 0:
            c = slice(0, d["jc"] + 1)
            rec.update(last_c=d["close"][d["jc"]], hi_c=d["high"][c].max(), lo_c=d["low"][c].min(),
                       last_c_mod=int(d["mod"][d["jc"]]), s1_end=d["s1_end"])
        if d["cpi"] >= 0:
            k = d["cpi"]
            rec.update(cprint=d["close"][k], cp_mod=int(d["mod"][k]), cp_flat=bool(d["high"][k] == d["low"][k]),
                       v_auc=float(d["volume"][k]), v_post=float(d["volume"][k + 1:].sum()),
                       n_post=int((d["volume"][k + 1:] > 0).sum()), last_mod=int(d["mod"][-1]),
                       pre_vol=float(d["volume"][(d["mod"] >= CONT_END) & (d["mod"] < CLOSE_MIN)].sum()))
        out.append(rec)
    return out


def universe(days: pd.DataFrame) -> dict[str, dict]:
    """U(d) exactly as round 13: mean value over the 20 sessions before d >= Rp 10 bn and prior close >= Rp 100.
    Value = {date: (prior close, prior close above its 20-session mean close)}."""
    d = days[["code", "date", "cprint", "last_c", "value"]].sort_values(["code", "date"]).copy()
    d["pcl"] = d["cprint"].fillna(d["last_c"])
    g = d.groupby("code")
    d["pc"] = g["pcl"].shift(1)
    d["val20"] = g["value"].transform(lambda s: s.shift(1).rolling(20, min_periods=15).mean())
    d["ma20"] = g["pcl"].transform(lambda s: s.shift(1).rolling(20, min_periods=15).mean())
    d["up20"] = d["pc"] > d["ma20"]
    u = d[(d["val20"] >= VAL_FLOOR) & (d["pc"] >= PX_FLOOR)]
    return {c: {t: (pc, bool(up)) for t, pc, up in zip(x["date"], x["pc"], x["up20"], strict=True)}
            for c, x in u.groupby("code")}
