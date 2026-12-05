"""Round 7 relative search (copied from the round 6 rebound simulator): panel loader and a fast long-only simulator that mirrors `edgewise.backtest.engine.run` for daily
crypto (entry at the next open with slippage, intrabar stop with gap fills, exit_when / time stop at the next open,
partials, breakeven, SL+ lock, early take-profit, ATR trail, fees, slippage and funding as `Costs`). It is a search
tool only: every finalist is re-run through the real engine (`engine_check.py`) and `calibrate.py` compares the two
trade by trade. R is per unit of initial quantity, so sizing (risk %, 20% cap, equity) drops out exactly.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

FEE = 0.001            # spot taker, per side (markets.yaml crypto.fees.spot_taker_pct 0.1)
SLIP_MAJOR, SLIP_ALT = 0.0002, 0.0010   # batch.crypto_tier: BTC and ETH majors 2 bps, others 10 bps
FUND_DAY = 0.0003      # 0.01% per 8 hours = 0.03% a day, on the entry notional (engine.Costs.funding_pct_8h)


class Panel:
    def __init__(self) -> None:
        d = pd.read_parquet(lib.OUT / "panel.parquet")
        assert d.index.max() < lib.CUT
        self.df = d
        self.n = len(d)
        self.t = d.index
        self.day = np.asarray((d.index - pd.Timestamp("1970-01-01", tz="UTC")).days, dtype=np.int64)
        px = {"open", "high", "low", "close", "volume", "quote_volume", "atr14"}
        # features stay float32 (about 230 columns x 455k rows); prices and the ATR are float64
        self.X = {c: d[c].to_numpy(float if c in px else np.float32) for c in d.columns if d[c].dtype.kind in "fiu"}
        for c in ("top40", "top100", "top150", "top250", "perp"):
            self.X[c] = d[c].to_numpy(bool)
        self.sym = d["sym"].to_numpy()
        key = d["sym"] + "#" + d["listing"].astype(str)
        codes, _ = pd.factorize(key)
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
        self.o, self.h, self.l, self.c = (self.X[k].tolist() for k in ("open", "high", "low", "close"))
        self.atr = self.X["atr14"]
        self.in_train = self.t < lib.TRAIN_END
        self.in_val = (self.t >= lib.VAL_START) & (self.t < lib.CUT)
        self.month = d.index.strftime("%Y-%m").to_numpy()
        self.symcode = pd.factorize(d["sym"])[0].astype(np.int64)
        self.monthcode = pd.factorize(self.month)[0].astype(np.int64)
        self.year = d.index.year.to_numpy()
        self._atr_cache: dict[int, list[float]] = {}

    def atr_list(self, n: int) -> list[float]:
        if n not in self._atr_cache:
            from edgewise.ta.indicators import atr as atr_fn
            out = np.full(self.n, np.nan)
            for s in np.unique(self.seg):
                ix = np.flatnonzero(self.seg == s)
                seg = self.df.iloc[ix][["open", "high", "low", "close", "volume"]]
                out[ix] = atr_fn(seg, n).to_numpy()
            self._atr_cache[n] = out.tolist()
        return self._atr_cache[n]


def _spec_man(man: dict | None):
    man = man or {}
    parts = sorted(((float(x["at_r"]), float(x["pct"]) / 100) for x in man.get("partials") or []))
    be = man.get("breakeven_at_r")
    locks = [(float(x["at_r"]), float(x["to_r"])) for x in man.get("lock") or []]
    early_min = float((man.get("take_early") or {}).get("min_r", 0.5))
    tr = man.get("trail") or {}
    return parts, None if be is None else float(be), locks, early_min, tr


def simulate(P: Panel, sig: np.ndarray, sd: np.ndarray, xl: np.ndarray | None, tstop: int | None,
             man: dict | None = None, early: np.ndarray | None = None, target: dict | None = None,
             cost_mult: float = 1.0, one_at_a_time: bool = True) -> dict[str, np.ndarray]:
    """Trades for signal bars `sig` (flat indices, ascending). Entry bar = signal + 1 (same listing). Returns arrays
    entry bar `i`, exit bar `k`, net R `r`, reason code `why` (0 stop, 1 rule, 2 time, 3 end, 4 early, 5 target)."""
    o, h, l, c = P.o, P.h, P.l, P.c
    parts, be_r, locks, early_min, tr = _spec_man(man)
    tr_mult, tr_after = float(tr.get("mult", 0) or 0), float(tr.get("after_r", 0) or 0)
    tr_atr = P.atr_list(int(tr.get("length", 14))) if tr_mult > 0 else None
    fee, fund = FEE * cost_mult, FUND_DAY * cost_mult
    tkind = (target or {}).get("type", "none")
    tval = float((target or {}).get("value", (target or {}).get("mult", 0)) or 0)
    atr14 = P.atr
    out_i, out_k, out_r, out_w = [], [], [], []
    free_from = -1
    xlb = xl
    for j in sig:
        i = j + 1
        if i < free_from or P.is_last[j]:
            continue
        dist = sd[j]
        if not (dist > 0 and np.isfinite(dist)):
            continue
        slip = P.slip[i] * cost_mult
        entry = o[i] * (1 + slip)
        stop = entry - dist
        if tkind == "none":
            tgt = np.inf
        elif tkind == "rr":
            tgt = entry + dist * tval
        elif tkind == "atr":
            tgt = entry + (atr14[j] if np.isfinite(atr14[j]) else dist) * tval
        else:  # percent
            tgt = entry + c[j] * tval / 100
        end = P.end[i]
        best = entry
        nxt = 0
        qrem = 1.0
        realized = 0.0
        exit_k, exit_px, why = -1, 0.0, 3
        k = i
        while True:
            if k > i:
                # 2) exits decided on the previous close
                kk = k - 1
                if xlb is not None and xlb[kk]:
                    exit_k, exit_px, why = k, o[k], 1
                    break
                if early is not None and early[kk] and (c[kk] - entry) >= early_min * dist:
                    exit_k, exit_px, why = k, o[k], 4
                    break
                if tstop and (k - i) >= tstop:
                    exit_k, exit_px, why = k, o[k], 2
                    break
                # 3a) management from bars closed before this one
                if be_r is not None or locks or tr_atr is not None:
                    reached = (best - entry) / dist
                    if be_r is not None and reached >= be_r:
                        stop = max(stop, entry * (1 + 2 * fee + 2 * slip))
                    for at, to in locks:
                        if reached >= at:
                            stop = max(stop, entry + to * dist)
                    if tr_atr is not None and reached >= tr_after and tr_atr[kk] == tr_atr[kk]:
                        stop = max(stop, best - tr_mult * tr_atr[kk])
            oi, hi, li = o[k], h[k], l[k]
            hit_stop = oi <= stop or li <= stop
            while not hit_stop and nxt < len(parts):
                at, pct = parts[nxt]
                lvl = entry + at * dist
                if not hi >= lvl:
                    break
                q = min(pct, qrem)
                nxt += 1
                if 0 < q < qrem - 1e-12:
                    fill = max(lvl, oi) * (1 - slip)
                    realized += q * ((fill - entry) - fill * fee - entry * fund * (k - i))
                    qrem -= q
            if oi <= stop:
                exit_k, exit_px, why = k, oi, 0
                break
            if li <= stop:
                exit_k, exit_px, why = k, stop, 0
                break
            if hi >= tgt:
                exit_k, exit_px, why = k, (max(tgt, oi) if oi >= tgt else tgt), 5
                break
            if hi > best:
                best = hi
            if k >= end:
                exit_k, exit_px, why = k, c[k], 3
                break
            k += 1
        fill = exit_px * (1 - slip)
        rem = (fill - entry) - fill * fee - entry * fund * (exit_k - i)
        pnl = realized + qrem * rem - entry * fee
        out_i.append(i)
        out_k.append(exit_k)
        out_r.append(pnl / dist)
        out_w.append(why)
        free_from = exit_k + 1 if one_at_a_time else -1
    return {"i": np.asarray(out_i, np.int64), "k": np.asarray(out_k, np.int64), "r": np.asarray(out_r, float),
            "why": np.asarray(out_w, np.int8)}


def one_trade(P: Panel, j: int, sd_j: float, xl, tstop, man=None, early=None, target=None, cost_mult=1.0) -> float:
    """R of a single trade from signal bar j with no blocking (for the random-entry checks)."""
    r = simulate(P, np.asarray([j]), _Const(sd_j, j, P.n), xl, tstop, man, early, target, cost_mult)
    return float(r["r"][0]) if len(r["r"]) else float("nan")


class _Const:
    """sd lookup that returns `v` at one index (single-trade simulate calls)."""

    def __init__(self, v: float, j: int, n: int) -> None:
        self.v, self.j = v, j

    def __getitem__(self, j: int) -> float:
        return self.v if j == self.j else float("nan")


def simulate_short(P: Panel, sig: np.ndarray, sd, xs: np.ndarray | None, tstop: int | None,
                   man: dict | None = None, early: np.ndarray | None = None, target: dict | None = None,
                   cost_mult: float = 1.0) -> dict[str, np.ndarray]:
    """`simulate` mirrored for shorts (engine d = -1): entry at the next open less slippage, stop above, partials and
    locks below, exit rule `xs` (exit_short_when) at the next open."""
    o, h, l, c = P.o, P.h, P.l, P.c
    parts, be_r, locks, early_min, tr = _spec_man(man)
    tr_mult, tr_after = float(tr.get("mult", 0) or 0), float(tr.get("after_r", 0) or 0)
    tr_atr = P.atr_list(int(tr.get("length", 14))) if tr_mult > 0 else None
    fee, fund = FEE * cost_mult, FUND_DAY * cost_mult
    tkind = (target or {}).get("type", "none")
    tval = float((target or {}).get("value", (target or {}).get("mult", 0)) or 0)
    atr14 = P.atr
    out_i, out_k, out_r, out_w = [], [], [], []
    free_from = -1
    for j in sig:
        i = j + 1
        if i < free_from or P.is_last[j]:
            continue
        dist = sd[j]
        if not (dist > 0 and np.isfinite(dist)):
            continue
        slip = P.slip[i] * cost_mult
        entry = o[i] * (1 - slip)
        stop = entry + dist
        if tkind == "none":
            tgt = -np.inf
        elif tkind == "rr":
            tgt = entry - dist * tval
        elif tkind == "atr":
            tgt = entry - (atr14[j] if np.isfinite(atr14[j]) else dist) * tval
        else:
            tgt = entry - c[j] * tval / 100
        end = P.end[i]
        best = entry
        nxt = 0
        qrem = 1.0
        realized = 0.0
        k = i
        while True:
            if k > i:
                kk = k - 1
                if xs is not None and xs[kk]:
                    exit_k, exit_px, why = k, o[k], 1
                    break
                if early is not None and early[kk] and (entry - c[kk]) >= early_min * dist:
                    exit_k, exit_px, why = k, o[k], 4
                    break
                if tstop and (k - i) >= tstop:
                    exit_k, exit_px, why = k, o[k], 2
                    break
                if be_r is not None or locks or tr_atr is not None:
                    reached = (entry - best) / dist
                    if be_r is not None and reached >= be_r:
                        stop = min(stop, entry * (1 - 2 * fee - 2 * slip))
                    for at, to in locks:
                        if reached >= at:
                            stop = min(stop, entry - to * dist)
                    if tr_atr is not None and reached >= tr_after and tr_atr[kk] == tr_atr[kk]:
                        stop = min(stop, best + tr_mult * tr_atr[kk])
            oi, hi, li = o[k], h[k], l[k]
            hit_stop = oi >= stop or hi >= stop
            while not hit_stop and nxt < len(parts):
                at, pct = parts[nxt]
                lvl = entry - at * dist
                if not li <= lvl:
                    break
                q = min(pct, qrem)
                nxt += 1
                if 0 < q < qrem - 1e-12:
                    fill = min(lvl, oi) * (1 + slip)
                    realized += q * ((entry - fill) - fill * fee - entry * fund * (k - i))
                    qrem -= q
            if oi >= stop:
                exit_k, exit_px, why = k, oi, 0
                break
            if hi >= stop:
                exit_k, exit_px, why = k, stop, 0
                break
            if li <= tgt:
                exit_k, exit_px, why = k, (min(tgt, oi) if oi <= tgt else tgt), 5
                break
            if li < best:
                best = li
            if k >= end:
                exit_k, exit_px, why = k, c[k], 3
                break
            k += 1
        fill = exit_px * (1 + slip)
        rem = (entry - fill) - fill * fee - entry * fund * (exit_k - i)
        pnl = realized + qrem * rem - entry * fee
        out_i.append(i)
        out_k.append(exit_k)
        out_r.append(pnl / dist)
        out_w.append(why)
        free_from = exit_k + 1
    return {"i": np.asarray(out_i, np.int64), "k": np.asarray(out_k, np.int64), "r": np.asarray(out_r, float),
            "why": np.asarray(out_w, np.int8)}
