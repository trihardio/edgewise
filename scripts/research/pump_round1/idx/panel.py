"""Pump round 1, IDX agent: one global bar panel (all stocks concatenated) with the causal features every idea reads.

Everything here at index i uses bars <= i only (rolling windows end at i, or at i-1 where the name says `prev`).
Lock flags per the protocol: a bar with high == low that moved >= 7% from the prior close.
"""
from __future__ import annotations

from types import SimpleNamespace

import numpy as np
import pandas as pd

from data import load_panel
from edgewise.ta.indicators import atr as atr_fn

LOCK = 0.07


def _r(x: np.ndarray, w: int, fn: str) -> np.ndarray:
    return getattr(pd.Series(x).rolling(w, min_periods=w), fn)().to_numpy()


def _nxt_ok(ok: np.ndarray) -> np.ndarray:
    """First index >= i with ok[i] true (stock-local), -1 if none."""
    idx = np.flatnonzero(ok)
    pos = np.searchsorted(idx, np.arange(len(ok)))
    return np.where(pos < len(idx), idx[np.minimum(pos, max(len(idx) - 1, 0))] if len(idx) else -1, -1)


def build() -> SimpleNamespace:
    np.seterr(all="ignore")
    P = load_panel()
    syms = sorted(P)
    cols: dict[str, list[np.ndarray]] = {}
    off = 0
    starts, ends = [], []
    for sid, s in enumerate(syms):
        d = P[s]
        n = len(d)
        o, h, l, c, v = (d[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume"))
        days = d.index.values.astype("datetime64[D]").astype(np.int64)
        ret = np.full(n, np.nan)
        ret[1:] = c[1:] / c[:-1] - 1
        val = c * v
        flat = h == l
        lock_up = flat & (ret >= LOCK)
        lock_dn = flat & (ret <= -LOCK)
        v20p = pd.Series(_r(val, 20, "mean")).shift(1).to_numpy()  # mean value of the 20 sessions before i
        lo20 = _r(l, 20, "min")
        pa = _r((c / lo20 >= 2).astype(float), 20, "max") > 0  # pump_expr part A (price >= 2x its 20d low, last 20 sessions)
        pb = _r((ret >= 0.15).astype(float), 10, "mean") * 10 >= 3 - 1e-9  # part B (>= 3 sessions up 15%+ within 10)
        pump = pa | pb
        pump = np.where(np.isnan(lo20) | np.isnan(_r(ret, 10, "mean")), False, pump)
        # I2 helpers: peak multiple in the 25 sessions before i, drawdown from that peak, heavy down days before i
        m20 = c / lo20
        pk = pd.Series(m20).rolling(25, min_periods=25).max().shift(1).to_numpy()  # best "x its 20d low" in i-25..i-1
        pkc = pd.Series(c).rolling(25, min_periods=25).max().shift(1).to_numpy()  # peak close in i-25..i-1
        dd_prev = np.full(n, np.nan)
        dd_prev[1:] = c[:-1] / pkc[1:] - 1  # close of i-1 against that peak
        heavy = (ret <= -0.06).astype(float)
        heavy5 = pd.Series(heavy).rolling(5, min_periods=5).sum().shift(1).to_numpy()  # heavy down days in i-5..i-1
        lock5 = pd.Series(lock_dn.astype(float)).rolling(5, min_periods=5).sum().shift(1).to_numpy()
        vol5p = pd.Series(_r(v, 5, "mean")).shift(1).to_numpy()
        f = {
            "o": o, "h": h, "l": l, "c": c, "v": v, "day": days, "ret": ret, "val": val,
            "year": d.index.year.to_numpy(), "ym": d.index.year.to_numpy() * 12 + d.index.month.to_numpy() - 1,
            "sid": np.full(n, sid), "lock_up": lock_up, "lock_dn": lock_dn,
            "val20": _r(val, 20, "mean"), "val20p": v20p, "vmult": val / v20p, "vr5": v / vol5p,
            "minvol5": _r(v, 5, "min"),
            "base": pd.Series(_r(h, 20, "max")).shift(1).to_numpy() / pd.Series(lo20).shift(1).to_numpy() - 1,
            "run5": np.r_[[np.nan] * 6, c[5:-1] / c[:-6] - 1] if n > 6 else np.full(n, np.nan),
            "pump": pump, "pkm": pk, "dd_prev": dd_prev, "heavy5": heavy5, "lock5": lock5,
            "atr14": atr_fn(d, 14).to_numpy(float),
            "sma3": _r(c, 3, "mean"), "sma5": _r(c, 5, "mean"),
            "lprev": np.r_[np.nan, l[:-1]], "retp": np.r_[np.nan, ret[:-1]], "gap": np.r_[np.nan, o[1:] / c[:-1] - 1],
            "closeloc": np.where(h > l, (c - l) / np.where(h > l, h - l, 1), 1.0),
            "nxt_up": np.where((nu := _nxt_ok(~lock_up)) >= 0, nu + off, -1),
            "nxt_dn": np.where((nd := _nxt_ok(~lock_dn)) >= 0, nd + off, -1),
            "end": np.full(n, off + n - 1), "pos": np.arange(n),
        }
        for k, a in f.items():
            cols.setdefault(k, []).append(a)
        starts.append(off)
        ends.append(off + n - 1)
        off += n
    G = SimpleNamespace(**{k: np.concatenate(v) for k, v in cols.items()})
    G.syms, G.start_of, G.end_of, G.n = syms, np.array(starts), np.array(ends), off
    assert int(G.day.max()) < int(np.datetime64("2024-01-01").astype("datetime64[D]").astype(np.int64))
    return G


def day_of(s: str) -> int:
    return int(np.datetime64(s).astype("datetime64[D]").astype(np.int64))
