"""Daily simulator for the W2 bear families (PREREG.md "Common mechanics").

Per coin (Binance spot daily bars, dead pairs included) it builds features per listing segment, the point-in-time
membership (pit_top100.json, rank = list order; from 2020 the USDT-M perp must exist), and the actual funding series.
`walk_all` walks a trade from EVERY possible signal day at once (vectorised over days), so real signals and both
random controls read the same precomputed R. Engine conventions (src/edgewise/backtest/engine.py): fill at the next
open with slippage, stop/target fixed from the fill with the signal-time distance, stop first inside a bar, a gap
through the stop fills at the open, exit rules and time stops decided on a close and filled at the next open, every
fill slipped, taker fee on both legs.
"""
from __future__ import annotations

import json
import pickle

import numpy as np
import pandas as pd

import common as C
from edgewise.ta import indicators as ind

FEE, FLAT = 0.0005, 0.0001  # perp taker a side (config/markets.yaml); flat funding per 8 h where no series covers
SLIP = {"BTCUSDT": 0.0002, "ETHUSDT": 0.0002}  # majors 2 bps, others 10 bps
SLIP_ALT = 0.001
GAP_DAYS, MIN_BARS = 5, 60
PERP_START = pd.Timestamp("2020-01-01", tz="UTC")
CACHE = C.OUT / "coins.pkl"


def _perp_of(sym: str, perps: set[str]) -> str | None:
    base = sym[:-4]
    return next((p for p in (f"{base}USDT", f"1000{base}USDT", f"1000000{base}USDT", f"1M{base}USDT") if p in perps), None)


def _funding(perp: str) -> pd.Series | None:
    for d in ("funding", "funding_archive"):  # `funding` is the longer copy (to 2026-11-27) where it exists
        f = C.BV / d / f"{perp}.parquet"
        if f.exists():
            r = pd.read_parquet(f)["rate"].astype(float)
            r.index = pd.DatetimeIndex(r.index).floor("s")
            return r[~r.index.duplicated()].sort_index()
    return None


def build(refresh: bool = False) -> dict:
    """Every coin ever in pit_top100: bars, features, membership, funding. Cached in out/coins.pkl."""
    if CACHE.exists() and not refresh:
        return pickle.loads(CACHE.read_bytes())
    mem = json.loads((C.BV / "pit_top100.json").read_text())
    rank = {(m, s): i + 1 for m, v in mem.items() for i, s in enumerate(v)}
    coins = sorted({s for v in mem.values() for s in v})
    perps = {p.stem for d in ("funding", "funding_archive", "perp_1h") for p in (C.BV / d).glob("*.parquet")}
    out = {}
    for sym in coins:
        f = C.BV / "spot_1d" / f"{sym}.parquet"
        if not f.exists():
            continue
        d = pd.read_parquet(f)[["open", "high", "low", "close", "volume"]].astype(float)
        d.index = pd.DatetimeIndex(d.index).normalize()
        d = d[~d.index.duplicated()].sort_index()
        seg = (d.index.to_series().diff().dt.days.fillna(1) > GAP_DAYS).cumsum().to_numpy()
        feats = []
        for s in np.unique(seg):
            x = d[seg == s].copy()
            c, h, l_ = x["close"], x["high"], x["low"]
            x["nbar"] = np.arange(len(x))
            x["sma10"], x["sma20"], x["sma50"] = c.rolling(10).mean(), c.rolling(20).mean(), c.rolling(50).mean()
            x["atr"] = ind.atr(x, 14)
            x["hi3"] = h.rolling(3).max()
            x["lo5"] = l_.rolling(5).min()
            x["low20p"], x["low55p"] = l_.shift(1).rolling(20).min(), l_.shift(1).rolling(55).min()
            x["hi10p"] = h.shift(1).rolling(10).max()
            x["minc5p"] = c.shift(1).rolling(5).min()
            x["r7"], x["r30"] = c / c.shift(7) - 1, c / c.shift(30) - 1
            x["prevc"], x["prevh"] = c.shift(1), h.shift(1)
            feats.append(x)
        d = pd.concat(feats)
        d["seg"] = seg
        months = d.index.strftime("%Y-%m")
        d["rank"] = [rank.get((m, sym), np.nan) for m in months]
        perp = _perp_of(sym, perps)
        fr = _funding(perp) if perp else None
        p0 = p1 = None
        if perp:
            firsts, lasts = [], []
            if fr is not None and len(fr):
                firsts.append(fr.index.min()), lasts.append(fr.index.max())
            pf = C.BV / "perp_1h" / f"{perp}.parquet"
            if pf.exists():
                ix = pd.read_parquet(pf, columns=["close"]).index
                firsts.append(ix.min()), lasts.append(ix.max())
            if firsts:
                p0, p1 = min(firsts).normalize(), max(lasts).normalize()
                if p1 >= pd.Timestamp("2026-10-30", tz="UTC"):
                    p1 = pd.Timestamp("2027-01-01", tz="UTC")  # alive at the data end
        ix = d.index
        perp_ok = (ix < PERP_START) | ((p0 is not None) & (ix >= (p0 if p0 is not None else ix[0])) &
                                       (ix <= (p1 if p1 is not None else ix[0])))
        d["member"] = d["rank"].notna() & perp_ok & (d["nbar"] >= MIN_BARS) & (d["volume"] > 0) & (d["high"] > d["low"])
        # funding: mean of settlements over the 3 days to the close of t, [t-2d 00:00, t+1d 00:00), >= 6 settlements
        if fr is not None and len(fr):
            ft = (fr.index.as_unit("s").asi8).astype(np.int64)
            cum = np.concatenate([[0.0], np.cumsum(fr.to_numpy())])
            a = (ix - pd.Timedelta("2D")).as_unit("s").asi8
            b = (ix + pd.Timedelta("1D")).as_unit("s").asi8
            ia, ib = np.searchsorted(ft, a, "left"), np.searchsorted(ft, b, "left")
            n = ib - ia
            d["f3"] = np.where(n >= 6, (cum[ib] - cum[ia]) / np.maximum(n, 1), np.nan)
            fund = (ft, cum)
        else:
            d["f3"] = np.nan
            fund = None
        out[sym] = {"d": d, "fund": fund, "perp": perp, "slip": SLIP.get(sym, SLIP_ALT)}
    CACHE.write_bytes(pickle.dumps(out))
    return out


def btc_frame(coins: dict) -> pd.DataFrame:
    b = coins["BTCUSDT"]["d"]
    x = pd.DataFrame(index=b.index)
    c = b["close"]
    x["b_r3"], x["b_r7"], x["b_r30"] = c / c.shift(3) - 1, c / c.shift(7) - 1, c / c.shift(30) - 1
    x["b_close"], x["b_low20p"] = c, b["low"].shift(1).rolling(20).min()
    x["lab"] = C.label_of_day(pd.Series(x.index))
    return x


def walk_all(d: pd.DataFrame, fund, slip: float, side: int, dist: np.ndarray, k: float | None, H: int,
             xr: np.ndarray | None, mult: float = 1.0) -> tuple[np.ndarray, np.ndarray]:
    """R (and exit bar index) of a trade signalled at the close of every bar t (NaN where dist is not usable)."""
    o, h, l_, c = (d[x].to_numpy(float) for x in ("open", "high", "low", "close"))
    seg = d["seg"].to_numpy()
    N = len(d)
    fee, sl, flat = FEE * mult, slip * mult, FLAT * mult
    t = np.arange(N)
    e = t + 1
    ok = np.isfinite(dist) & (dist > 0) & (e < N)
    ok[ok] &= seg[e[ok]] == seg[t[ok]]
    R = np.full(N, np.nan)
    X = np.full(N, -1)
    if not ok.any():
        return R, X
    ti, ei = t[ok], e[ok]
    dv = dist[ok]
    E = o[ei] * (1 + side * sl)
    S = E - side * dv
    T = E + side * k * dv if k else np.full(len(E), np.nan)
    alive = np.ones(len(E), bool)
    exitp = np.full(len(E), np.nan)
    exitj = np.full(len(E), -1)
    intrabar = np.zeros(len(E), bool)
    for m in range(H + 1):
        j = ei + m
        inseg = (j < N)
        inseg[inseg] &= seg[np.minimum(j, N - 1)[inseg]] == seg[ti[inseg]]
        # end of the listing segment / data: out at the last close
        eod = alive & ~inseg
        if eod.any():
            jl = j[eod] - 1
            exitp[eod], exitj[eod] = c[jl] * (1 - side * sl), jl
            alive &= ~eod
        jj = np.minimum(j, N - 1)
        if m == H:  # time stop at this open
            ts = alive
            exitp[ts], exitj[ts] = o[jj[ts]] * (1 - side * sl), jj[ts]
            alive &= ~ts
            break
        if m > 0 and xr is not None:  # exit rule decided on the previous close
            xx = alive & xr[jj - 1]
            exitp[xx], exitj[xx] = o[jj[xx]] * (1 - side * sl), jj[xx]
            alive &= ~xx
        oo, hh, ll = o[jj], h[jj], l_[jj]
        if side == 1:
            gap = alive & (m > 0) & (oo <= S)
            stp = alive & ~gap & (ll <= S)
            tgt = alive & ~gap & ~stp & np.isfinite(T) & (hh >= T)
            px_g, px_s, px_t = oo, S, np.where(oo >= T, oo, T)
        else:
            gap = alive & (m > 0) & (oo >= S)
            stp = alive & ~gap & (hh >= S)
            tgt = alive & ~gap & ~stp & np.isfinite(T) & (ll <= T)
            px_g, px_s, px_t = oo, S, np.where(oo <= T, oo, T)
        for msk, px, ib in ((gap, px_g, False), (stp, px_s, True), (tgt, px_t, True)):
            if msk.any():
                exitp[msk], exitj[msk], intrabar[msk] = px[msk] * (1 - side * sl), jj[msk], ib
                alive &= ~msk
        if not alive.any():
            break
    gross = side * (exitp - E) / E
    fees = fee * (1 + exitp / E)
    day = d.index.as_unit("s").asi8
    ent_ts = day[ei]
    ex_ts = np.where(intrabar, day[exitj] + 12 * 3600, day[exitj] - 1)
    hours = np.maximum(ex_ts - ent_ts, 0) / 3600
    fund_cost = flat * hours / 8  # charged against the position (long and short alike), the engine's floor
    if fund is not None:
        ft, cum = fund
        cover = (ft[0] <= ent_ts) & (ex_ts <= ft[-1] + 8 * 3600)
        ia, ib = np.searchsorted(ft, ent_ts, "right"), np.searchsorted(ft, ex_ts, "right")
        actual = side * (cum[ib] - cum[ia])  # long pays positive rates, short receives them
        fund_cost = np.where(cover, actual, fund_cost)
    net = gross - fees - fund_cost
    R[ti] = net * E / dv
    X[ti] = exitj
    return R, X


def _selfcheck() -> None:
    """A long that gaps to its target, a short stopped intrabar, a time stop: hand-computed R."""
    ix = pd.date_range("2018-01-01", periods=6, freq="D", tz="UTC")
    d = pd.DataFrame({"open": [10, 10, 10, 10, 10, 10.0], "high": [10, 10.5, 10.4, 10.3, 10.2, 10],
                      "low": [10, 9.9, 9.8, 9.9, 9.95, 10], "close": [10, 10.2, 10.1, 10, 10, 10.0], "seg": 0}, index=ix)
    dist = np.array([1.0, np.nan, np.nan, np.nan, np.nan, np.nan])
    # long from t=0: E = 10*(1.001) = 10.01, target 2R = 12.01 never; stop 9.01 never; time stop H=2 -> open of bar 3
    R, X = walk_all(d, None, 0.001, 1, dist, 2, 2, None)
    E, Xp = 10.01, 10 * 0.999
    exp = ((Xp - E) / E - 0.0005 * (1 + Xp / E) - 0.0001 * 48 / 8) * E / 1.0
    assert X[0] == 3 and abs(R[0] - exp) < 1e-6, (R[0], exp, X[0])
    # short from t=0 with dist 0.3: E = 9.99, stop 10.29, bar 1 high 10.5 -> stopped at 10.29*1.001
    R, X = walk_all(d, None, 0.001, -1, np.where(np.arange(6) == 0, 0.3, np.nan), 2, 5, None)
    E, Xp = 9.99, 10.29 * 1.001
    exp = (-(Xp - E) / E - 0.0005 * (1 + Xp / E) - 0.0001 * 12 / 8) * E / 0.3
    assert X[0] == 1 and abs(R[0] - exp) < 1e-6, (R[0], exp)


if __name__ == "__main__":
    _selfcheck()
    coins = build(refresh=True)
    n = sum(v["d"]["member"].sum() for v in coins.values())
    print(len(coins), "coins;", int(n), "member coin-days")
