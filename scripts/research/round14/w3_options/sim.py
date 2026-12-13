"""Engines for W3. Engine M (model, any day at 08:00 UTC) and engine Q (real quotes at the monthly snapshots).
See PREREG.md for every rule. No filter or version logic here: this file turns (coin, entry, structure) into a trade.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from calib import COINS, DBUCKETS, DGRID, TBUCKETS, TGRID, load_snap, series  # noqa: E402
from common import OUT, b76, delta, grid_step, strike_for_delta  # noqa: E402

FEE, CAP, DFEE = 0.0003, 0.125, 0.00015
S = series()
# PREREG deviation D1: k and half-spreads pooled from the 2024-11..2026-12 prints; basis from perpetual funding.
K_POOL = pd.read_csv(OUT / "calib_k_pooled.csv")
K_REG = pd.read_csv(OUT / "calib_k_regime.csv")
H_POOL = pd.read_csv(OUT / "calib_hs_pooled.csv")
REG = pd.read_csv(Path(__file__).resolve().parent.parent / "regimes_crypto.csv", index_col=0, parse_dates=True)["regime"]
KMODE = {"mode": "pooled", "kscale": 1.0}  # sensitivity switches set by the runner


def _fund(coin: str) -> pd.Series:
    f = pd.read_csv(Path(__file__).resolve().parent / "cache" / f"funding_{coin}.csv", index_col=0, parse_dates=True).iloc[:, 0]
    return (f.rolling("7D").mean() * 3 * 365).rename("basis")


FUND = {c: _fund(c) for c in COINS}
FUND_T = {c: FUND[c].index.as_unit("ns").asi8 for c in COINS}


def fixing(coin: str, t: pd.Timestamp) -> float:
    v = S[coin]["delivery"].get(t)
    if v is None or not np.isfinite(v):
        v = S[coin]["perp"].get(t, np.nan)
    return float(v)


def dvol_at(coin: str, t: pd.Timestamp) -> float:
    return float(S[coin]["dvol"].get(t, np.nan))


@dataclass
class Cal:
    kput: np.ndarray   # [len(TGRID), len(DGRID)]
    kcall: np.ndarray
    hs: np.ndarray     # [6 delta buckets, 2 tenor buckets]
    basis: float


def _ktab(coin: str, mode: str, lab: str, side: str) -> np.ndarray:
    k = K_REG[(K_REG.coin == coin) & (K_REG.regime == lab)] if mode == "regime" else K_POOL[K_POOL.coin == coin]
    if mode == "regime" and not len(k):
        k = K_POOL[K_POOL.coin == coin]
    return k[k.side == side].pivot(index="T", columns="d", values="k").reindex(index=TGRID, columns=DGRID).to_numpy()


@lru_cache(maxsize=None)
def _cal(coin: str, mode: str, lab: str, basis: float, kscale: float) -> Cal:
    h = H_POOL[H_POOL.coin == coin]
    hs = np.full((len(DBUCKETS) - 1, len(TBUCKETS) - 1), np.nan)
    for r in h.itertuples():
        hs[int(r.db), int(r.tb)] = r.hs
    for tb in range(hs.shape[1]):  # an empty bucket takes its neighbour's value
        for db in range(hs.shape[0] - 2, -1, -1):
            if not np.isfinite(hs[db, tb]):
                hs[db, tb] = hs[db + 1, tb]
        for db in range(1, hs.shape[0]):
            if not np.isfinite(hs[db, tb]):
                hs[db, tb] = hs[db - 1, tb]
    return Cal(_ktab(coin, mode, lab, "put") * kscale, _ktab(coin, mode, lab, "call") * kscale, hs, basis)


def cal_at(coin: str, t: pd.Timestamp) -> Cal | None:
    """Calibration in force at t: pooled (or regime) k, pooled spreads, funding basis known at t."""
    i = int(np.searchsorted(FUND_T[coin], t.as_unit("ns").value, side="right")) - 1
    basis = round(float(FUND[coin].iloc[i]), 4) if i >= 0 else 0.0
    lab = REG.get(t.normalize() - pd.Timedelta(days=1), "none") if KMODE["mode"] == "regime" else "-"
    return _cal(coin, KMODE["mode"], lab, basis, KMODE["kscale"])


def _kvec(tab: np.ndarray, tau_days: np.ndarray) -> np.ndarray:
    """k over DGRID at each tau (rows), linear in T, flat outside TGRID."""
    out = np.empty((len(tau_days), tab.shape[1]))
    for j in range(tab.shape[1]):
        out[:, j] = np.interp(tau_days, TGRID, tab[:, j])
    return out


def sigma(k, f, tau_days, dv, cal: Cal):
    """Model IV at strike k (arrays over marks): out-of-the-money side's smile, fixed point on |delta|."""
    k, f, tau_days, dv = np.broadcast_arrays(*(np.asarray(x, float) for x in (k, f, tau_days, dv)))
    call = k >= f
    t = np.maximum(tau_days, 1e-4) / 365.0
    kp, kc = _kvec(cal.kput, tau_days.ravel()), _kvec(cal.kcall, tau_days.ravel())
    kk = np.where(call.ravel()[:, None], kc, kp)
    s = dv.ravel() / 100 * kk[:, -1]
    rows = np.arange(len(kk))
    for _ in range(5):
        d = np.abs(delta(f.ravel(), k.ravel(), t.ravel(), s, call.ravel()))
        d = np.clip(d, DGRID[0], 0.5)
        j = np.clip(np.searchsorted(DGRID, d, side="right"), 1, len(DGRID) - 1)
        w = (d - DGRID[j - 1]) / (DGRID[j] - DGRID[j - 1])
        s = dv.ravel() / 100 * (kk[rows, j - 1] * (1 - w) + kk[rows, j] * w)
    return s.reshape(k.shape), call


def leg_values(k, f, spot, tau_days, dv, cal: Cal):
    """(put value, half-spread in USD) for a PUT at k, and the same for a CALL, both in USD at spot conversion."""
    s, otm_call = sigma(k, f, tau_days, dv, cal)
    t = np.maximum(np.asarray(tau_days, float), 1e-4) / 365.0
    conv = np.asarray(spot, float) / np.asarray(f, float)
    put = b76(f, k, t, s, False) * conv
    call = b76(f, k, t, s, True) * conv
    otm = np.where(otm_call, call, put)  # the out-of-the-money twin sets the spread (parity links the two)
    d = np.abs(delta(f, k, t, s, otm_call))
    db = np.clip(np.searchsorted(DBUCKETS, d, side="right") - 1, 0, len(DBUCKETS) - 2)
    tb = np.clip(np.searchsorted(TBUCKETS, np.asarray(tau_days, float), side="right") - 1, 0, len(TBUCKETS) - 2)
    half = cal.hs[db, tb] * otm
    return put, call, half


STRUCT = {  # legs: (is_call, which delta key, sign: -1 sold, +1 bought)
    "PCS": [(False, "short", -1), (False, "wing", +1)],
    "CCS": [(True, "short", -1), (True, "wing", +1)],
    "IC": [(False, "short", -1), (False, "wing", +1), (True, "short", -1), (True, "wing", +1)],
}


def legs_for(coin, struct, dshort, dwing, f, T, dv, cal, spot):
    """Strikes on the listed grid: short nearest its target delta, wing nearest its target and at least a step further."""
    step = grid_step(coin, spot)
    out = []
    for is_call, which, sign in STRUCT[struct]:
        tgt = dshort if which == "short" else dwing
        side_tab = cal.kcall if is_call else cal.kput
        kv = _kvec(side_tab, np.array([T * 365.0]))[0]
        s_t = dv / 100 * np.interp(tgt, DGRID, kv)
        kx = strike_for_delta(f, T, s_t, tgt, is_call)
        out.append([is_call, which, sign, round(kx / step) * step])
    for is_call in (False, True):
        sh = [x for x in out if x[0] == is_call and x[1] == "short"]
        wg = [x for x in out if x[0] == is_call and x[1] == "wing"]
        if sh and wg:
            ks, kw = sh[0][3], wg[0][3]
            if is_call and kw <= ks:
                wg[0][3] = ks + step
            if not is_call and kw >= ks:
                wg[0][3] = ks - step
    return out


def fee(spot, price, fee_mult):
    return np.minimum(FEE * spot, CAP * price) * fee_mult


def trade_m(coin: str, t0: pd.Timestamp, struct: str, dshort: float, dwing: float, tenor: int, mgmt: str,
            fee_mult: float = 1.0, hs_mult: float = 1.0, combo: bool = False) -> dict | None:
    """Engine M: one structure entered at t0 (an 08:00 UTC fixing), daily 08:00 checks, settled at the expiry fixing."""
    cal, spot, dv = cal_at(coin, t0), fixing(coin, t0), dvol_at(coin, t0)
    texp = t0 + pd.Timedelta(days=tenor)
    st = fixing(coin, texp)
    if cal is None or not all(np.isfinite([spot, dv, st])):
        return None
    T = tenor / 365.0
    f = spot * np.exp(cal.basis * T)
    legs = legs_for(coin, struct, dshort, dwing, f, T, dv, cal, spot)
    k = np.array([x[3] for x in legs])
    is_call = np.array([x[0] for x in legs])
    sign = np.array([x[2] for x in legs])
    put, call, half = leg_values(k, np.full(len(k), f), np.full(len(k), spot), np.full(len(k), tenor), np.full(len(k), dv), cal)
    mark = np.where(is_call, call, put)
    fill = mark + sign * half * hs_mult  # sold: mark - half; bought: mark + half
    credit = float(np.sum(-sign * fill))
    if credit <= 0 or np.any(fill <= 0):
        return None
    fin = fee(spot, fill, fee_mult)
    fees_in = float(max(fin[sign < 0].sum(), fin[sign > 0].sum()) if combo else fin.sum())
    wput = float(np.sum(np.where(~is_call, -sign * k, 0)))   # short K - long K for puts
    wcall = float(np.sum(np.where(is_call, sign * k, 0)))    # long K - short K for calls
    width = max(wput, wcall)
    maxloss = width - credit + fees_in + 2 * DFEE * fee_mult * float(k[sign < 0].max())
    exit_t, how = texp, "expiry"
    pnl = None
    if mgmt != "hold":
        days = pd.date_range(t0 + pd.Timedelta(days=1), texp - pd.Timedelta(days=1), freq="D")
        sp = np.array([fixing(coin, d) for d in days])
        dvs = np.array([dvol_at(coin, d) for d in days])
        ok = np.isfinite(sp) & np.isfinite(dvs)
        days, sp, dvs = days[ok], sp[ok], dvs[ok]
        n, nl = len(days), len(k)
        cost, fees_out = np.full(n, np.nan), np.full(n, np.nan)
        cals = [cal_at(coin, d) for d in days]
        for c_obj in {id(c): c for c in cals}.values():  # one vectorised pass per calibration in force
            sel = np.array([c is c_obj for c in cals])
            tau = np.array([(texp - d).total_seconds() / 86400.0 for d in days[sel]])
            f_d = sp[sel] * np.exp(c_obj.basis * tau / 365.0)
            rep = lambda x: np.repeat(x, nl)  # noqa: E731
            p, c, h = leg_values(np.tile(k, sel.sum()), rep(f_d), rep(sp[sel]), rep(tau), rep(dvs[sel]), c_obj)
            m = np.where(np.tile(is_call, sel.sum()), c, p).reshape(-1, nl)
            px = np.maximum(m + (-sign) * h.reshape(-1, nl) * hs_mult, 0.0)  # buy back sold at ask, sell bought at bid
            cost[sel] = np.sum(-sign * px, axis=1)
            fo = fee(sp[sel][:, None], px, fee_mult)
            fees_out[sel] = (np.maximum(fo[:, sign < 0].sum(1), fo[:, sign > 0].sum(1)) if combo else fo.sum(1))
        tp = (mgmt in ("TP50", "TP50+SL2x")) & (cost + fees_out <= 0.5 * credit)
        sl = (mgmt in ("SL2x", "TP50+SL2x")) & (cost + fees_out >= 3.0 * credit)
        hit = np.flatnonzero(tp | sl)
        if len(hit):
            i = int(hit[0])
            pnl = credit - float(cost[i]) - fees_in - float(fees_out[i])
            exit_t, how = days[i], "TP" if tp[i] else "SL"
    if pnl is None:
        intr = np.where(is_call, np.maximum(st - k, 0), np.maximum(k - st, 0))
        payoff = float(np.sum(-sign * intr))
        dfee = float(np.sum(np.minimum(DFEE * st, CAP * intr) * fee_mult))
        pnl = credit - payoff - fees_in - dfee
    return {"coin": coin, "entry": t0, "exit": exit_t, "how": how, "spot": spot, "dvol": dv, "credit": credit,
            "width": width, "maxloss": maxloss, "pnl": pnl, "R": pnl / maxloss, "fees_in": fees_in,
            "strikes": "/".join(f"{x:g}" for x in k)}


# Engine Q: real quotes at the snapshots --------------------------------------------------------------------------
@lru_cache(maxsize=None)
def snap(day: pd.Timestamp) -> pd.DataFrame:
    return load_snap(day)


def trade_q(coin: str, day: pd.Timestamp, struct: str, dshort: float, dwing: float, tenor: int,
            fee_mult: float = 1.0, extra_half: bool = False) -> dict | None:
    """Engine Q: entry at the 00:00 UTC snapshot, sold legs at the real bid, bought legs at the real ask, hold to expiry.
    extra_half: also pay one more half-spread per leg (the 2x-cost stress)."""
    df = snap(day)
    g = df[df.coin == coin]
    spot = float(S[coin]["perp"].get(day, np.nan))
    if not len(g) or not np.isfinite(spot):
        return None
    lo, hi = (4, 10) if tenor == 7 else (21, 38)
    ex = g[(g["T"] >= lo) & (g["T"] <= hi)].drop_duplicates("expiration")
    if not len(ex):
        return None
    e = ex.iloc[(ex["T"] - tenor).abs().argmin()]
    ch = g[g.expiration == e.expiration]
    texp = pd.Timestamp(int(e.expiration / 1e3), unit="ms", tz="UTC")
    st = S[coin]["delivery"].get(texp, np.nan)
    if not np.isfinite(st):
        return None
    rows = []
    for is_call, which, sign in STRUCT[struct]:
        side = ch[(ch.type == ("call" if is_call else "put"))].copy()
        tgt = dshort if which == "short" else dwing
        side = side[side.bid_price > 0] if sign < 0 else side[side.ask_price > 0]
        if not len(side):
            return None
        side["gap"] = (side.delta.abs() - tgt).abs()
        rows.append([is_call, which, sign, side])
    chosen = []
    for is_call in (False, True):
        sh = [r for r in rows if r[0] == is_call and r[1] == "short"]
        wg = [r for r in rows if r[0] == is_call and r[1] == "wing"]
        if not sh:
            continue
        s_row = sh[0][3].sort_values("gap").iloc[0]
        w = wg[0][3]
        w = w[w.strike_price > s_row.strike_price] if is_call else w[w.strike_price < s_row.strike_price]
        if not len(w):
            return None
        w_row = w.sort_values("gap").iloc[0]
        chosen += [(is_call, -1, s_row), (is_call, +1, w_row)]
    k = np.array([r.strike_price for _, _, r in chosen])
    is_call = np.array([c for c, _, _ in chosen])
    sign = np.array([s for _, s, _ in chosen])
    px = np.array([(r.bid_price if s < 0 else r.ask_price) for _, s, r in chosen]) * spot
    mid = np.array([(r.bid_price + r.ask_price) / 2 if (r.bid_price > 0 and r.ask_price > 0) else np.nan
                    for _, _, r in chosen]) * spot
    if extra_half:
        half = np.where(np.isfinite(mid), np.abs(px - mid), 0.0)
        px = px + sign * half  # sold leg one more half lower, bought leg one more half higher
    credit = float(np.sum(-sign * px))
    if credit <= 0 or np.any(px <= 0):
        return None
    fees_in = float(fee(spot, px, fee_mult).sum())
    wput = float(np.sum(np.where(~is_call, -sign * k, 0)))
    wcall = float(np.sum(np.where(is_call, sign * k, 0)))
    width = max(wput, wcall)
    maxloss = width - credit + fees_in + 2 * DFEE * fee_mult * float(k[sign < 0].max())
    intr = np.where(is_call, np.maximum(st - k, 0), np.maximum(k - st, 0))
    pnl = credit - float(np.sum(-sign * intr)) - fees_in - float(np.sum(np.minimum(DFEE * st, CAP * intr) * fee_mult))
    return {"coin": coin, "entry": day, "exit": texp, "how": "expiry", "spot": spot, "credit": credit, "width": width,
            "maxloss": maxloss, "pnl": pnl, "R": pnl / maxloss, "T": float(e["T"]),
            "strikes": "/".join(f"{x:g}" for x in k),
            "deltas": "/".join(f"{r.delta:.3f}" for _, _, r in chosen)}
