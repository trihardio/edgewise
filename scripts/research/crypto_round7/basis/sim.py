"""Basis search: panel arrays, a fast single-trade simulator that mirrors `edgewise.backtest.engine.run` for daily
crypto (ported from crypto_round6/rebound/sim.py, long and short in one loop), exit maps and one-position-per-coin
sequencing. Search tool only: `calibrate.py` checks it trade by trade against the real engine and every finalist's
numbers come from the real engine (`engine_run.py`). R is per unit of initial quantity, so sizing drops out exactly.

Exit map (per exit configuration and side): for every row j where a signal could fire (premium known, finite ATR,
not a listing's last bar), the net R and exit row of ONE trade entered at row j+1's open, no blocking.
Sequencing: signals in row order; a signal is taken only if its entry row is after the previous trade's exit row.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

FEE = 0.001            # spot taker per side (config/markets.yaml crypto.fees.spot_taker_pct 0.10)
SLIP_MAJOR, SLIP_ALT = 0.0002, 0.0010   # batch.crypto_tier: BTC and ETH 2 bps, every other coin 10 bps
FUND_DAY = 0.0003      # 0.01% per 8 hours on the entry notional (engine Costs.funding_pct_8h), per daily bar held


class Panel:
    def __init__(self) -> None:
        d = pd.read_parquet(lib.OUT / "panel.parquet")
        assert d.index.max() < lib.CUT
        self.df, self.n, self.t = d, len(d), d.index
        self.day = np.asarray((d.index - pd.Timestamp("1970-01-01", tz="UTC")).days, dtype=np.int64)
        self.X = {c: d[c].to_numpy(float) for c in d.columns if d[c].dtype.kind in "fiu"}
        for c in ("top40", "top100", "top250"):
            self.X[c] = d[c].to_numpy(bool)
        self.sym = d["sym"].to_numpy()
        self.seg = pd.factorize(d["sym"] + "#" + d["listing"].astype(str))[0].astype(np.int64)
        self.is_last = np.r_[self.seg[1:] != self.seg[:-1], True]
        end = np.empty(self.n, np.int64)
        e = self.n - 1
        for i in range(self.n - 1, -1, -1):
            if self.is_last[i]:
                e = i
            end[i] = e
        self.end = end
        self.slip = np.where(np.isin(self.sym, ["BTCUSDT", "ETHUSDT"]), SLIP_MAJOR, SLIP_ALT)
        self.o, self.h, self.l, self.c = (self.X[k].tolist() for k in ("open", "high", "low", "close"))
        self.atr = self.X["atr14"]
        self.month = d.index.strftime("%Y-%m").to_numpy()
        self.year = d.index.year.to_numpy()
        self.symcode = pd.factorize(d["sym"])[0].astype(np.int64)
        self.monthcode = pd.factorize(self.month)[0].astype(np.int64)
        # a signal can fire at row j: premium known, finite ATR, entry bar j+1 in the same listing
        self.can = np.isfinite(self.X["bas1"]) & np.isfinite(self.atr) & (self.atr > 0) & ~self.is_last
        self._atr_cache: dict[int, list[float]] = {14: self.atr.tolist()}

    def window(self, which: str) -> np.ndarray:
        """Entry-row mask (the entry bar's own time)."""
        if which == "train":
            return (self.t >= lib.TRAIN_START) & (self.t < lib.TRAIN_END)
        if which == "val":
            return (self.t >= lib.VAL_START) & (self.t < lib.CUT)
        return np.ones(self.n, bool)


def _man(man: dict | None):
    man = man or {}
    parts = sorted(((float(x["at_r"]), float(x["pct"]) / 100) for x in man.get("partials") or []))
    be = man.get("breakeven_at_r")
    locks = [(float(x["at_r"]), float(x["to_r"])) for x in man.get("lock") or []]
    tr = man.get("trail") or {}
    return parts, None if be is None else float(be), locks, tr


def one(P: Panel, j: int, d: int, dist: float, xr, ts: int | None, man: dict | None, target: tuple | None,
        cost_mult: float = 1.0, entry_px: float | None = None, skip_first: bool = False) -> tuple[float, int]:
    """(net R, exit row) of one trade from signal row j, direction d (+1 long, -1 short). `xr`: exit-rule bool array
    (checked on the previous close, exit at the next open) or None. `entry_px`: a limit fill price on row j+1 instead
    of the open (used by the finalist limit-entry variant only); `skip_first`: an intrabar limit fill, so the fill
    bar's high (low for shorts) may come before the fill: no partial or target on that bar, the stop still counts."""
    o, h, l, c = P.o, P.h, P.l, P.c
    parts, be_r, locks, tr = _man(man)
    tr_mult, tr_after = float(tr.get("mult", 0) or 0), float(tr.get("after_r", 0) or 0)
    tr_atr = P._atr_cache[int(tr.get("length", 14))] if tr_mult > 0 else None
    fee, fund = FEE * cost_mult, FUND_DAY * cost_mult
    i = j + 1
    slip = P.slip[i] * cost_mult
    entry = (o[i] if entry_px is None else entry_px) * (1 + d * slip)
    stop = entry - d * dist
    if target is None:
        tgt = d * np.inf
    elif target[0] == "rr":
        tgt = entry + d * dist * target[1]
    else:  # price (limit-entry variant: the plain version's target price)
        tgt = target[1]
    end = P.end[i]
    best, nxt, qrem, realized = entry, 0, 1.0, 0.0
    k = i
    while True:
        if k > i:
            kk = k - 1
            if xr is not None and xr[kk]:
                xk, px = k, o[k]
                break
            if ts and (k - i) >= ts:
                xk, px = k, o[k]
                break
            if be_r is not None or locks or tr_atr is not None:
                reached = d * (best - entry) / dist
                if d == 1:
                    if be_r is not None and reached >= be_r:
                        stop = max(stop, entry * (1 + 2 * fee + 2 * slip))
                    for at, to in locks:
                        if reached >= at:
                            stop = max(stop, entry + to * dist)
                    if tr_atr is not None and reached >= tr_after and tr_atr[kk] == tr_atr[kk]:
                        stop = max(stop, best - tr_mult * tr_atr[kk])
                else:
                    if be_r is not None and reached >= be_r:
                        stop = min(stop, entry * (1 - 2 * fee - 2 * slip))
                    for at, to in locks:
                        if reached >= at:
                            stop = min(stop, entry - to * dist)
                    if tr_atr is not None and reached >= tr_after and tr_atr[kk] == tr_atr[kk]:
                        stop = min(stop, best + tr_mult * tr_atr[kk])
        oi, hi, li = o[k], h[k], l[k]
        if d == 1:
            gap_stop, hit_stop = oi <= stop, oi <= stop or li <= stop
        else:
            gap_stop, hit_stop = oi >= stop, oi >= stop or hi >= stop
        first = skip_first and k == i
        while not hit_stop and not first and nxt < len(parts):
            at, pct = parts[nxt]
            lvl = entry + d * at * dist
            if not (hi >= lvl if d == 1 else li <= lvl):
                break
            q = min(pct, qrem)
            nxt += 1
            if 0 < q < qrem - 1e-12:
                fill = (max(lvl, oi) if d == 1 else min(lvl, oi)) * (1 - d * slip)
                realized += q * (d * (fill - entry) - fill * fee - entry * fund * (k - i))
                qrem -= q
        if gap_stop:
            xk, px = k, oi
            break
        if hit_stop:
            xk, px = k, stop
            break
        if d == 1 and hi >= tgt and not first:
            xk, px = k, (oi if oi >= tgt else tgt)
            break
        if d == -1 and li <= tgt and not first:
            xk, px = k, (oi if oi <= tgt else tgt)
            break
        if d == 1 and hi > best:
            best = hi
        if d == -1 and li < best:
            best = li
        if k >= end:
            xk, px = k, c[k]
            break
        k += 1
    fill = px * (1 - d * slip)
    rem = d * (fill - entry) - fill * fee - entry * fund * (xk - i)
    return (realized + qrem * rem - entry * fee) / dist, xk


# ── exit configurations ────────────────────────────────────────────────────────────────────────────────────────
MAN_PB = {"partials": [{"at_r": 1.0, "pct": 50}], "breakeven_at_r": 1.0}
TRAIL = {"trail": {"length": 14, "mult": 3.0, "after_r": 1.0}}


def exit_space() -> list[dict]:
    out = []
    for m in (1.5, 2.5):
        for tg in ("rr2", "rr3", "none", "trail"):
            for ts in (7, 14, 30):
                for mg in ("plain", "pb"):
                    for xr in (0, 1):
                        out.append({"m": m, "tg": tg, "ts": ts, "mg": mg, "xr": xr})
    return out


def xid(x: dict) -> str:
    tm = f"_tm{x['tm']}" if "tm" in x else ""
    return f"m{x['m']}_{x['tg']}{tm}_t{x['ts']}_{x['mg']}_x{x['xr']}"


def cfg_parts(x: dict) -> tuple[tuple | None, dict | None]:
    """(target, manage) of an exit configuration; tg = rr<k> | none | trail (trail mult `tm`, default 3)."""
    target = ("rr", float(x["tg"][2:])) if x["tg"].startswith("rr") else None
    man = {}
    if x["mg"] == "pb":
        man |= MAN_PB
    if x["tg"] == "trail":
        man |= {"trail": {**TRAIL["trail"], "mult": float(x.get("tm", 3.0))}}
    return target, man or None


def exit_rule(P: Panel, d: int, on: int) -> np.ndarray | None:
    """Exit when the premium is back at its 90-day mean: long zscore(basis(1), 90) > 0, short < 0."""
    if not on:
        return None
    z = P.X["zb90"]
    return (z > 0) if d == 1 else (z < 0)


def build_map(P: Panel, x: dict, d: int, rows: np.ndarray | None = None, cost_mult: float = 1.0) -> tuple[np.ndarray, np.ndarray]:
    target, man = cfg_parts(x)
    xr = exit_rule(P, d, x["xr"])
    xr = None if xr is None else xr.tolist()
    R, XK = np.full(P.n, np.nan), np.full(P.n, -1, np.int64)
    atr = P.atr
    for j in (np.flatnonzero(P.can) if rows is None else rows):
        r, k = one(P, int(j), d, x["m"] * atr[j], xr, x["ts"], man, target, cost_mult)
        R[j], XK[j] = r, k
    return R, XK


def map_path(x: dict, d: int) -> Path:
    p = lib.OUT / "maps"
    p.mkdir(exist_ok=True)
    return p / f"{'L' if d == 1 else 'S'}_{xid(x)}.npz"


def load_map(x: dict, d: int) -> tuple[np.ndarray, np.ndarray]:
    z = np.load(map_path(x, d))
    return z["R"], z["XK"]


def sequence(sig: np.ndarray, R: np.ndarray, XK: np.ndarray) -> np.ndarray:
    """Signal rows (ascending) -> taken signal rows, one position per coin listing."""
    out, free = [], -1
    for j in sig.tolist():
        if j + 1 < free:
            continue
        r = R[j]
        if r != r:
            continue
        out.append(j)
        free = XK[j] + 1
    return np.asarray(out, np.int64)
