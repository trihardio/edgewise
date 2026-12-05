"""Listing search: panel of arrays and a fast two-sided daily simulator that mirrors `edgewise.backtest.engine.run`
(entry at the next open with slippage, intrabar stop with gap fills, time stop and exit rule at the next open, partial
take-profits, break-even, SL+, ATR trail, fee, slippage and the engine's flat funding as `Costs`). A search tool only:
`engine_check.py` runs every finalist through the real engine and compares trade by trade. R is per unit quantity.

`real_funding=True` replaces the engine's flat 0.01%/8h by the coin's real perp funding settlements (a long pays a
positive rate, a short receives it) for coins that have a funding history; others keep the flat charge.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import panel as pn  # noqa: E402

FEE = 0.001
SLIP_MAJOR, SLIP_ALT = 0.0002, 0.0010
FUND_DAY = 0.0003
FPANEL = lib.OUT / "fund_cum.parquet"


def _fund_cum(P: pd.DataFrame) -> np.ndarray:
    """Cumulative perp funding (sum of settlement rates strictly before the bar's open) per panel row; NaN = no data."""
    if FPANEL.exists():
        f = pd.read_parquet(FPANEL)["fc"].to_numpy()
        assert len(f) == len(P)
        return f
    L = lib.listings().set_index("sym")
    out = np.full(len(P), np.nan)
    sym = P["sym"].to_numpy()
    t_ns = P.index.as_unit('ns').asi8
    for s in np.unique(sym):
        p = L.loc[s, "perp"]
        if p is None or p != p:
            continue
        r = lib.funding(p)
        if r is None or r.empty:
            continue
        ix = np.flatnonzero(sym == s)
        cum = r.cumsum()
        pos = cum.index.as_unit('ns').asi8.searchsorted(t_ns[ix], side="left") - 1      # settlements strictly before the open
        vals = np.where(pos >= 0, cum.to_numpy()[np.clip(pos, 0, None)], 0.0)
        before_first = t_ns[ix] <= cum.index.as_unit('ns').asi8[0]
        vals[before_first] = np.nan                                         # no history yet
        out[ix] = vals
    pd.DataFrame({"fc": out}).to_parquet(FPANEL)
    return out


class Panel:
    def __init__(self) -> None:
        d = pn.load_panel()  # file order: symbol, listing segment, time ascending (contiguous segments)
        self.df = d.reset_index()
        assert self.df["time"].max() < lib.CUT
        self.n = len(d)
        self.t = self.df["time"]
        epoch = pd.Timestamp("1970-01-01", tz="UTC")
        self.day = (self.t - epoch).dt.days.to_numpy()
        self.X = {c: self.df[c].to_numpy(float) for c in self.df.columns if self.df[c].dtype.kind in "fiu"}
        self.sym = self.df["sym"].to_numpy()
        self.segkey = (self.df["sym"] + "#" + self.df["seg"].astype(str)).to_numpy()
        codes, _ = pd.factorize(self.segkey)
        self.seg = codes.astype(np.int64)
        last = np.r_[self.seg[1:] != self.seg[:-1], True]
        self.is_last = last
        end = np.empty(self.n, np.int64)
        e = self.n - 1
        for i in range(self.n - 1, -1, -1):
            if last[i]:
                e = i
            end[i] = e
        self.end = end
        self.slip = np.where(np.isin(self.sym, ["BTCUSDT", "ETHUSDT"]), SLIP_MAJOR, SLIP_ALT)
        self.o, self.h, self.l, self.c = (self.X[k].tolist() for k in ("o", "h", "l", "c"))
        self.atr = self.X["atr14"]
        self.age = self.X["age"].astype(np.int64)
        pf = self.df["perp_first"]
        self.pday = (pf.dt.floor("D") - epoch).dt.days.to_numpy().astype(float)   # NaN where the coin has no perp
        self.age_p = self.day - self.pday                 # days since the perp's first candle (NaN: no perp ever)
        self.perp_ok = np.isfinite(self.age_p) & (self.age_p >= 0)
        self.fc = _fund_cum(d)
        self.month = self.t.dt.strftime("%Y-%m").to_numpy()
        self.year = self.t.dt.year.to_numpy()
        self._atr: dict[int, list[float]] = {}

    def atr_list(self, n: int) -> list[float]:
        if n not in self._atr:
            from edgewise.ta.indicators import atr as atr_fn
            out = np.full(self.n, np.nan)
            for s in np.unique(self.seg):
                ix = np.flatnonzero(self.seg == s)
                seg = self.df.iloc[ix].set_index("time")[["o", "h", "l", "c", "qv"]]
                seg.columns = ["open", "high", "low", "close", "volume"]
                out[ix] = atr_fn(seg, n).to_numpy()
            self._atr[n] = out.tolist()
        return self._atr[n]


def spec_man(man: dict | None):
    man = man or {}
    parts = sorted(((float(x["at_r"]), float(x["pct"]) / 100) for x in man.get("partials") or []))
    be = man.get("breakeven_at_r")
    locks = [(float(x["at_r"]), float(x["to_r"])) for x in man.get("lock") or []]
    tr = man.get("trail") or {}
    return parts, None if be is None else float(be), locks, tr


def simulate(P: Panel, sig: np.ndarray, d: int, dist: np.ndarray, tstop: int | None, target: tuple | None = None,
             man: dict | None = None, xexit: np.ndarray | None = None, cost_mult: float = 1.0,
             real_funding: bool = False, one_at_a_time: bool = True) -> dict[str, np.ndarray]:
    """Trades for signal bars `sig` (flat indices, ascending), direction d (+1 long, -1 short), stop distance `dist[j]`
    (price units, from the signal close). Entry bar = signal + 1 (same segment). Returns i (entry bar), k (exit bar),
    r (net R), why (0 stop, 1 rule, 2 time, 3 end, 5 target) and the real-funding R when asked."""
    o, h, l, c = P.o, P.h, P.l, P.c
    parts, be_r, locks, tr = spec_man(man)
    tr_mult, tr_after = float(tr.get("mult", 0) or 0), float(tr.get("after_r", 0) or 0)
    tr_atr = P.atr_list(int(tr.get("length", 14))) if tr_mult > 0 else None
    fee, fund = FEE * cost_mult, FUND_DAY * cost_mult
    tkind = target[0] if target else "none"
    tval = float(target[1]) if target else 0.0
    out_i, out_k, out_r, out_w = [], [], [], []
    free_from = -1
    for j in sig:
        i = j + 1
        if i < free_from or P.is_last[j]:
            continue
        dd = dist[j]
        if not (dd > 0 and np.isfinite(dd)):
            continue
        slip = P.slip[i] * cost_mult
        entry = o[i] * (1 + d * slip)
        stop = entry - d * dd
        if stop <= 0:
            continue
        tgt = entry + d * dd * tval if tkind == "rr" else np.nan
        end = P.end[i]
        best = entry
        nxt, qrem, realized = 0, 1.0, 0.0
        exit_k, exit_px, why = -1, 0.0, 3
        k = i
        while True:
            if k > i:
                kk = k - 1
                if xexit is not None and xexit[kk]:
                    exit_k, exit_px, why = k, o[k], 1
                    break
                if tstop and (k - i) >= tstop:
                    exit_k, exit_px, why = k, o[k], 2
                    break
                if be_r is not None or locks or tr_atr is not None:
                    reached = d * (best - entry) / dd
                    if be_r is not None and reached >= be_r:
                        be = entry * (1 + d * (2 * fee + 2 * slip))
                        stop = max(stop, be) if d == 1 else min(stop, be)
                    for at, to in locks:
                        if reached >= at:
                            lk = entry + d * to * dd
                            stop = max(stop, lk) if d == 1 else min(stop, lk)
                    if tr_atr is not None and reached >= tr_after and tr_atr[kk] == tr_atr[kk]:
                        t_ = best - d * tr_mult * tr_atr[kk]
                        stop = max(stop, t_) if d == 1 else min(stop, t_)
            oi, hi, li = o[k], h[k], l[k]
            hit_stop = (oi <= stop or li <= stop) if d == 1 else (oi >= stop or hi >= stop)
            while not hit_stop and nxt < len(parts):
                at, pct = parts[nxt]
                lvl = entry + d * at * dd
                if not ((hi >= lvl) if d == 1 else (li <= lvl)):
                    break
                q = min(pct, qrem)
                nxt += 1
                if 0 < q < qrem - 1e-12:
                    fill = (max(lvl, oi) if d == 1 else min(lvl, oi)) * (1 - d * slip)
                    realized += q * (d * (fill - entry) - fill * fee - entry * fund * (k - i))
                    qrem -= q
            if d == 1:
                if oi <= stop:
                    exit_k, exit_px, why = k, oi, 0
                    break
                if li <= stop:
                    exit_k, exit_px, why = k, stop, 0
                    break
                if np.isfinite(tgt) and hi >= tgt:
                    exit_k, exit_px, why = k, (max(tgt, oi) if oi >= tgt else tgt), 5
                    break
                best = max(best, hi)
            else:
                if oi >= stop:
                    exit_k, exit_px, why = k, oi, 0
                    break
                if hi >= stop:
                    exit_k, exit_px, why = k, stop, 0
                    break
                if np.isfinite(tgt) and li <= tgt:
                    exit_k, exit_px, why = k, (min(tgt, oi) if oi <= tgt else tgt), 5
                    break
                best = min(best, li)
            if k >= end:
                exit_k, exit_px, why = k, c[k], 3
                break
            k += 1
        fill = exit_px * (1 - d * slip)
        days = exit_k - i
        rem = d * (fill - entry) - fill * fee - entry * fund * days
        pnl = realized + qrem * rem - entry * fee
        if real_funding:
            f0, f1 = P.fc[i], P.fc[min(exit_k, P.n - 1)]
            if np.isfinite(f0) and np.isfinite(f1):
                pnl += entry * fund * days - d * (f1 - f0) * entry * cost_mult   # flat charge out, real settlements in
        out_i.append(i)
        out_k.append(exit_k)
        out_r.append(pnl / dd)
        out_w.append(why)
        free_from = exit_k + 1 if one_at_a_time else -1
    return {"i": np.asarray(out_i, np.int64), "k": np.asarray(out_k, np.int64), "r": np.asarray(out_r, float),
            "why": np.asarray(out_w, np.int8)}
