"""Crypto round 11, positioning: shared code (panel, positioning features, signals, basket simulator with liquidation,
event walker). Rules: data/results/research/crypto_round11/positioning/predeclared.md (written before any return).

Reuses round 10 xs_portfolio (`xs.universe`, `xs.basket`, `xs.metrics`, `xs.leg`) by import; `simulate` here is a copy
of `xs.simulate` with the protocol's short-leg liquidation added (xs.py is another family's file and is not edited).
Holdout guard: every array is cut < CUT and asserted unless `end` is passed explicitly (holdout.py only).
"""
from __future__ import annotations

import importlib.util
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
XSDIR = ROOT / "scripts" / "research" / "crypto_round10" / "xs_portfolio"
_spec = importlib.util.spec_from_file_location("xs_r10", XSDIR / "xs.py")
xs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(xs)
r9 = xs.r9
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_bybit import norm  # noqa: E402

CACHE = ROOT / "data" / "cache" / "binance_vision"
MY = ROOT / "data" / "cache" / "round11_positioning"
OUT = ROOT / "data" / "results" / "research" / "crypto_round11" / "positioning"
OUT.mkdir(parents=True, exist_ok=True)
CUT = pd.Timestamp("2024-07-01", tz="UTC")
FULL_END = pd.Timestamp("2026-11-01", tz="UTC")
MIN_ROWS = 144                                  # a day counts for a column with >= 144 of 288 valid 5-minute rows
MAJORS = {"BTCUSDT", "ETHUSDT"}


# ── price panel ────────────────────────────────────────────────────────────────────────────────────────────────────
def _daily(sym: str, end: pd.Timestamp) -> pd.DataFrame | None:
    """round 9 `_daily` plus the daily high and low."""
    f = CACHE / "perp_1h" / f"{sym}.parquet"
    if not f.exists():
        f = ROOT / "data" / "cache" / "round10_event_shorts" / "perp_1h" / f"{sym}.parquet"
    d = pd.read_parquet(f)
    gf = r9.OUT / "gapfill" / f"{sym}.parquet"
    if gf.exists():
        d = pd.concat([d, pd.read_parquet(gf)])
        d = d[~d.index.duplicated(keep="first")].sort_index()
    d = d[(d.index < end) & (d["quote_volume"] > 0)]
    assert d.empty or d.index.max() < end
    if d.empty:
        return None
    g = d.groupby(d.index.floor("D"))
    return pd.DataFrame({"open": g["open"].first(), "high": g["high"].max(), "low": g["low"].min(),
                         "close": g["close"].last(), "qv": g["quote_volume"].sum()})


def build_panel(end: pd.Timestamp) -> pd.DataFrame:
    tag = "design" if end == CUT else "full"
    f = MY / f"panel_{tag}.parquet"
    if f.exists():
        p = pd.read_parquet(f)
    else:
        syms = json.loads((CACHE / "perp_coin_symbols.json").read_text()) + ["ANTUSDT", "DUSDT", "MDTUSDT"]
        with ThreadPoolExecutor(4) as ex:
            dd = dict(zip(syms, ex.map(lambda s: _daily(s, end), syms)))
            ff = dict(zip(syms, ex.map(lambda s: r9._funding_daily(s, end), syms)))
        dd = {s: d for s, d in dd.items() if d is not None}
        parts = {k: pd.DataFrame({s: d[k] for s, d in dd.items()}).sort_index() for k in ("open", "high", "low", "close", "qv")}
        idx = pd.date_range(parts["close"].index[0], end - pd.Timedelta("1D"), freq="D")
        parts = {k: v.reindex(idx) for k, v in parts.items()}
        parts["fund"] = pd.DataFrame({s: ff[s] for s in dd if ff.get(s) is not None}).reindex(index=idx, columns=list(dd))
        p = pd.concat(parts, axis=1)
        p.to_parquet(f)
    p = p[p.index < end]
    assert p.index.max() < end, "holdout guard"
    return p


def data(end: pd.Timestamp = CUT) -> "xs.Data":
    p = build_panel(end)
    syms = [s for s in p["close"].columns if s not in xs.INDEX_PERPS]
    days = p.index
    fs, fk = xs._signal_funding(syms, days, end)
    D = xs.Data(arrays={"days": days, "syms": syms, "O": p["open"][syms].to_numpy(float),
                        "C": p["close"][syms].to_numpy(float), "QV": p["qv"][syms].fillna(0).to_numpy(float),
                        "F": p["fund"][syms].to_numpy(float), "cost": np.array([r9.side_cost(s) for s in syms]),
                        "FS": fs, "FK": fk})
    D.H = p["high"][syms].to_numpy(float)
    D.L = p["low"][syms].to_numpy(float)
    D.end = end
    D.col = {s: j for j, s in enumerate(syms)}
    return D


# ── positioning features (row d = UTC day d; a signal at t reads rows <= t-1) ──────────────────────────────────────
def binance_features(D, end: pd.Timestamp) -> dict[str, np.ndarray]:
    cols = {"tta_mean", "tta_last", "ttp_mean", "ttp_last", "ls_mean", "ls_last", "oi_last", "tk_mean"}
    A = {c: np.full((D.N, D.M), np.nan) for c in cols}
    key = {d.strftime("%Y-%m-%d"): i for i, d in enumerate(D.days)}
    for f in sorted((MY / "binance_daily").glob("*.parquet")):
        j = D.col.get(f.stem)
        if j is None:
            continue
        x = pd.read_parquet(f)
        x = x[pd.to_datetime(x["day"], utc=True) < end]
        assert x.empty or pd.Timestamp(x["day"].max(), tz="UTC") < end
        rows = np.array([key.get(d, -1) for d in x["day"]])
        ok = rows >= 0
        for c in cols:
            base = c.split("_")[0]
            v = x[c].to_numpy(float)
            v = np.where(x[f"{base}_n"].to_numpy() >= MIN_ROWS, v, np.nan)
            A[c][rows[ok], j] = v[ok]
    return A


def bybit_features(D, end: pd.Timestamp) -> dict[str, np.ndarray]:
    """Row d = the 1d snapshot stamped d 00:00 (used from day d+1 on, like a Binance day-d feature)."""
    A = {c: np.full((D.N, D.M), np.nan) for c in ("by_buy", "by_sell", "by_oi")}
    bykey = {norm(s): j for s, j in D.col.items()}
    for f in sorted((MY / "bybit").glob("*.parquet")):
        j = bykey.get(norm(f.stem))
        if j is None:
            continue
        x = pd.read_parquet(f)
        x = x[x.index < end]
        assert x.empty or x.index.max() < end
        x = x[~x.index.duplicated(keep="last")]
        rows = D.days.get_indexer(x.index.floor("D"))
        ok = rows >= 0
        for c, src in (("by_buy", "buy"), ("by_sell", "sell"), ("by_oi", "oi")):
            if src in x:
                v = x[src].to_numpy(float)
                v = np.where(v > 0, v, np.nan)
                A[c][rows[ok], j] = np.where(np.isnan(A[c][rows[ok], j]), v[ok], A[c][rows[ok], j])
    return A


def mean7(X: np.ndarray, t: int, leak: int = 0, need: int = 5) -> np.ndarray:
    w = X[t - 7 + leak:t + leak]
    n = np.isfinite(w).sum(axis=0)
    s = np.where(np.isfinite(w), w, 0.0).sum(axis=0)
    m = np.divide(s, n, out=np.full(X.shape[1], np.nan), where=n > 0)
    return np.where(n >= need, m, np.nan)


def pct_rank(x: np.ndarray) -> np.ndarray:
    return pd.Series(x).rank(pct=True).to_numpy()


# ── simulator (xs.simulate + liquidation of short legs) ───────────────────────────────────────────────────────────
def simulate(D, reb: np.ndarray, W: np.ndarray, k: float = 1.0, track: bool = False, liq: bool = True) -> dict:
    """Copy of round 10 xs.simulate. Added: a short leg whose daily high reaches 2x its last rebalance fill price is
    closed at 2x (at the open if the day opens above) with exit costs; flat until the next rebalance."""
    O, C, F, Hh = D.O, D.C, D.F, D.H
    N, M = D.N, D.M
    cost = D.cost * k
    q = np.zeros(M)
    ref = np.full(M, np.nan)
    E = 1.0
    eq = np.full(N, np.nan)
    eopen = np.zeros(len(reb))
    turn = np.zeros(len(reb))
    gross = np.zeros(len(reb))
    nliq = 0
    rmap = {int(t): i for i, t in enumerate(reb)}
    if track:
        cp, cf, cc = np.zeros(M), np.zeros(M), np.zeros(M)
        wk = np.zeros((len(reb), M))
        wn = np.zeros((len(reb), M))
    i_cur = -1
    for d in range(int(reb[0]), N):
        held = q != 0
        if d > reb[0] and held.any():
            miss = held & ~np.isfinite(O[d])
            if miss.any():
                c_vec = np.abs(q[miss] * C[d - 1, miss]) * cost[miss]
                E -= c_vec.sum()
                if track:
                    cc[miss] += c_vec / (E + c_vec.sum())
                    wk[i_cur, miss] -= c_vec
                q[miss] = 0.0
                held = q != 0
        i = rmap.get(d)
        start = C[d - 1] if d > 0 else O[d]
        if i is not None:
            if d > reb[0] and held.any():
                pv = np.zeros(M)
                pv[held] = q[held] * (O[d, held] - C[d - 1, held])
                E0 = E
                E += pv.sum()
                if track:
                    cp += pv / E0
                    wk[i_cur] += pv
            eopen[i] = E
            n = W[i] * E
            assert np.isfinite(O[d, n != 0]).all()
            cur = np.zeros(M)
            cur[held] = q[held] * O[d, held]
            delta = np.abs(n - cur)
            c_vec = delta * cost
            turn[i] = delta.sum() / E
            gross[i] = np.abs(n).sum() / E
            E0 = E
            E -= c_vec.sum()
            if track:
                cc += c_vec / E0
                wn[i] = n
                drop = (n == 0) & (cur != 0)
                wk[i, ~drop] -= c_vec[~drop]
                if i > 0:
                    wk[i - 1, drop] -= c_vec[drop]
            q = np.zeros(M)
            nz = n != 0
            q[nz] = n[nz] / O[d, nz]
            ref = np.where(nz, O[d], np.nan)
            i_cur = i
            held = nz
            start = O[d]
        pv = np.zeros(M)
        lq = np.zeros(M, bool)
        if held.any():
            if liq:
                lq = held & (q < 0) & (Hh[d] >= 2 * ref)
            ok = held & ~lq
            pv[ok] = q[ok] * (C[d, ok] - (start[ok]))
            if lq.any():
                px = np.maximum(2 * ref[lq], O[d, lq])          # gap above the liquidation price fills at the open
                pv[lq] = q[lq] * (px - start[lq])
        fv = np.zeros(M)
        if held.any():
            notional = np.abs(q[held] * O[d, held])
            rate = F[d, held]
            f = np.where(np.isfinite(rate), -np.sign(q[held]) * notional * np.nan_to_num(rate), -notional * xs.DEFAULT_FUND_DAY)
            if k != 1.0:
                f = np.where(f < 0, k * f, f)
            fv[held] = f
        assert np.isfinite(pv).all() and np.isfinite(fv).all()
        E0 = E
        E += pv.sum() + fv.sum()
        if track and held.any():
            cp += pv / E0
            cf += fv / E0
            wk[i_cur] += pv + fv
        if lq.any():
            px = np.maximum(2 * ref[lq], O[d, lq])
            c_vec = np.abs(q[lq] * px) * cost[lq]
            E -= c_vec.sum()
            if track:
                cc[lq] += c_vec / E0
                wk[i_cur, lq] -= c_vec
            q[lq] = 0.0
            nliq += int(lq.sum())
        eq[d] = E
    wr = np.append(eopen[1:], eq[N - 1]) / eopen - 1
    out = {"reb": reb, "eq": eq, "wr": wr, "turn": turn, "gross": gross, "liquidations": nliq}
    if track:
        out.update(cp=cp, cf=cf, cc=cc, wk=wk, wn=wn)
    return out


# ── event walker (long, 1h bars) ──────────────────────────────────────────────────────────────────────────────────
FEE, SLIP_MAJ, SLIP_ALT = 0.0005, 0.0002, 0.0010
DEFAULT_FUND_8H = 0.0001


def bars1h(sym: str, end: pd.Timestamp) -> pd.DataFrame | None:
    f = CACHE / "perp_1h" / f"{sym}.parquet"
    if not f.exists():
        f = ROOT / "data" / "cache" / "round10_event_shorts" / "perp_1h" / f"{sym}.parquet"
        if not f.exists():
            return None
    d = pd.read_parquet(f, columns=["open", "high", "low", "close", "quote_volume"])
    d = d[(d.index < end) & (d["quote_volume"] > 0)]
    assert d.empty or d.index.max() < end
    return d


def funding1(sym: str, end: pd.Timestamp) -> pd.Series | None:
    parts = [pd.read_parquet(f)["rate"] for sub in ("funding_archive", "funding")
             if (f := CACHE / sub / f"{sym}.parquet").exists()]
    if not parts:
        return None
    r = pd.concat(parts)
    r = r[r.index < end]
    return r[~r.index.duplicated(keep="first")].sort_index()


def long_trade(b: pd.DataFrame, fund: pd.Series | None, sym: str, entry_t: pd.Timestamp, atr: float,
               hold_h: int = 168, k: float = 1.0, stop_atr: float = 2.0, tgt_r: float = 2.0) -> dict | None:
    """Long from the open e of the first 1h bar at or after entry_t (within 1 h). Stop = e - stop_atr x atr, target =
    e + tgt_r x (e - stop). Stop checked before the target in a bar; a bar opening beyond either fills at its open.
    Time exit: close of the last bar before entry + hold_h. Cost per side (fee + slippage) x k; funding: settlements
    in (entry, exit], a long pays positive rates, paid funding x k; no settlement in a hold of 8 h or more = 0.01% per
    8 h against. Returns ret (fraction of notional) and R = ret / (1 - stop / e)."""
    j0 = int(b.index.searchsorted(entry_t))
    if j0 >= len(b) or b.index[j0] - entry_t >= pd.Timedelta("1h") or not np.isfinite(atr) or atr <= 0:
        return None
    o, h, lo, c = (b[x].to_numpy(float) for x in ("open", "high", "low", "close"))
    t = b.index
    e = o[j0]
    stop = e - stop_atr * atr
    target = e + tgt_r * (e - stop)
    if stop <= 0:
        return None
    t_end = t[j0] + pd.Timedelta(hours=hold_h)
    px, j, why = None, j0, "time"
    while j < len(b) and t[j] < t_end:
        if j > j0 and o[j] <= stop:
            px, why = o[j], "stop"
        elif lo[j] <= stop:
            px, why = stop, "stop"
        elif j > j0 and o[j] >= target:
            px, why = o[j], "target"
        elif h[j] >= target:
            px, why = target, "target"
        if px is not None:
            break
        j += 1
    if px is None:
        j = min(j, len(b)) - 1
        px = c[j]
        why = "time" if j + 1 < len(b) else "data_end"
    t_x = t[j] + pd.Timedelta("1h") if why in ("time", "data_end") else t[j]
    side = k * (FEE + (SLIP_MAJ if sym in MAJORS else SLIP_ALT))
    price_ret = px / e - 1
    s = fund[(fund.index > t[j0]) & (fund.index <= t_x)] if fund is not None else pd.Series(dtype=float)
    fr = -float(s.sum())
    if s.empty and (t_x - t[j0]) >= pd.Timedelta("8h"):
        fr = -DEFAULT_FUND_8H * (t_x - t[j0]) / pd.Timedelta("8h")
    if k != 1.0 and fr < 0:
        fr *= k
    ret = price_ret - side - side * (px / e) + fr
    risk = 1 - stop / e
    return {"entry_time": t[j0], "exit_time": t_x, "entry": e, "exit": px, "why": why, "ret": ret,
            "R": ret / risk, "price_ret": price_ret, "funding": fr}


def atr14(D, t: int, j: int) -> float:
    h, lo, c = D.H[t - 14:t, j], D.L[t - 14:t, j], D.C[t - 15:t - 1, j]
    tr = np.maximum(h - lo, np.maximum(np.abs(h - c), np.abs(lo - c)))
    return float(np.mean(tr)) if np.isfinite(tr).all() else np.nan
