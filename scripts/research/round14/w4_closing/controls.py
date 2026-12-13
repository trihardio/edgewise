"""Random-entry controls (PREREG.md "Controls"): same symbol on a random other day (same regime label, other calendar
month) and same day on a random other symbol. Same entry fill rule, same stop/target % distances, same exit rule."""
from __future__ import annotations

import pickle
import zlib
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

import core
from core import BUY, SELL, ceil_tick, exit_path, floor_tick, locked, tick

POOL: dict = {}
REG: dict = {}


def load_shared() -> None:
    global POOL, REG
    POOL = pickle.load(open(core.WORK / "pool.pkl", "rb"))
    r = pd.read_csv(core.HERE.parent / "regimes_idx.csv", parse_dates=["time"])
    r["d"] = r["time"].dt.tz_convert(None).dt.normalize()
    REG = dict(zip(r["d"], r["regime"], strict=True))


def regime_of(dt) -> str:
    return REG.get(pd.Timestamp(dt), "none")


def sim(p: dict, entry: str, D: int, stop_pct: float, tgt_pct: float) -> float:
    if entry == "C":
        o0 = float(p["open"][0])
        fill = o0 + tick(o0)
    else:
        fill = p["cp"]
    stop, tgt = floor_tick(fill * (1 - stop_pct)), ceil_tick(fill * (1 + tgt_pct))
    if not stop < fill:
        return np.nan
    dn = {k: p[k].astype(float) for k in ("open", "high", "low", "close")}
    if entry == "C" and locked(dn, False, p["ara"])[0]:
        return np.nan
    end = p["jc"] if D == 3 else p["s1_end"]
    ex, _, _ = exit_path([(dn, 0, end, p["arb"])], fill, stop, tgt, entry == "C")
    return (ex - fill - (BUY * fill + SELL * ex)) / (fill - stop)


def run(t: pd.DataFrame, entry: str, D: int, lo: pd.Timestamp, hi: pd.Timestamp, name: str, n_draws: int = 200) -> dict:
    """t: the real trades of one version (code, date, stop_pct, tgt_pct). lo/hi: the period the control days are drawn from."""
    rng = np.random.default_rng(14_000 + zlib.crc32(name.encode()) % 10_000)
    by_code: dict[str, list] = defaultdict(list)
    by_date: dict = defaultdict(list)
    for (c, d) in POOL:
        if lo <= d <= hi:
            by_code[c].append(d)
            by_date[d].append(c)
    labels = {(c, d): regime_of(d) for c in by_code for d in by_code[c]}
    Ra = np.full((len(t), n_draws), np.nan)
    Rb = np.full((len(t), n_draws), np.nan)
    fallback = 0
    for k, row in enumerate(t.itertuples()):
        sp, tp = row.stop_pct, row.tgt_pct
        lab = regime_of(row.date)
        cand = [d for d in by_code[row.code] if (d.year, d.month) != (row.date.year, row.date.month)]
        same = [d for d in cand if labels[(row.code, d)] == lab]
        if not same and cand:
            fallback += 1
        pool_a = same or cand
        if pool_a:
            for r_, i in enumerate(rng.integers(0, len(pool_a), n_draws)):
                Ra[k, r_] = sim(POOL[(row.code, pool_a[i])], entry, D, sp, tp)
        pool_b = [c for c in by_date[row.date] if c != row.code]
        if pool_b:
            for r_, i in enumerate(rng.integers(0, len(pool_b), n_draws)):
                Rb[k, r_] = sim(POOL[(pool_b[i], row.date)], entry, D, sp, tp)
    ma, mb = np.nanmean(Ra, axis=0), np.nanmean(Rb, axis=0)
    return {"a_mean": float(np.mean(ma)), "a_p95": float(np.percentile(ma, 95)), "b_mean": float(np.mean(mb)),
            "b_p95": float(np.percentile(mb, 95)), "a_fallback_trades": fallback,
            "a_valid": float(np.isfinite(Ra).mean()), "b_valid": float(np.isfinite(Rb).mean())}
