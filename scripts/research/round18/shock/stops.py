"""Hunted stops on Listing Decay Short v0: the stop acts on a touch (live rule) or only when a bar of N hours closes beyond it.
15m bars. stops.py design | sealed. Touch fill: `mid` = half way between the stop and the 15m high, `at` = the stop price (both + slippage).
Close fill: next 15m open + twice the slippage. hard = a touch stop kept at that multiple of the distance."""
import importlib.util, sys, zlib
import numpy as np
import pandas as pd
import events as V
H = V.H
sp = importlib.util.spec_from_file_location("p2panel", H.parents[1] / "round16/p2_data/panel.py"); pp = importlib.util.module_from_spec(sp); sp.loader.exec_module(pp)
CUT = pd.Timestamp("2024-01-01", tz="UTC"); FEE = {"binance": .0005, "bybit": .00055}; SLIP = {"major": 2e-4, "alt": 1e-3, "meme": 1e-2}
VERS = {"touch, mid fill": (0, 0, "mid"), "touch, stop-price fill": (0, 0, "at"), "close 1h": (1, 0, "mid"), "close 4h": (4, 0, "mid"), "close 1d": (24, 0, "mid"),
        "close 1h, hard 1.5": (1, 1.5, "mid"), "close 1h, hard 2": (1, 2, "mid"), "touch at 1.25x distance": (0, 1.25, "wide")}


def walk(d, dist, fee, slip, v, k=1.0, fund=None):
    n_h, hard, fill = v; fee, slip = fee * k, slip * k
    o, h, l, c, day, hod, ts = d; e = o[0] * (1 - slip)
    base = e + dist; stop, tgt, q, pnl, best, done = base, e - 2 * dist, 1.0, -fee * e, e, False
    be = e * (1 - 2 * fee - 2 * slip); wide = hard if fill == "wide" else 1.0; t0 = ts[0]; led = []

    def out(px, i, why, m=1):
        f = px * (1 + m * slip); p = pnl + (e - f) * q - fee * f * q
        if fund is not None:                                                  # a short receives positive funding on what is open
            tt, r = fund
            for a, b, w in led + [(t0, ts[i], q)]: p += e * w * r[(tt > a) & (tt <= b)].sum()
        return p / dist, i, why
    pend = False
    for i in range(len(o)):
        if i and day[i] != day[i - 1]:
            if day[i] - day[0] >= 60: return out(o[i], i, "time")
            if (e - best) / dist >= 1: stop = min(stop, be)
        if pend: return out(o[i], i, "stop", 2)
        t = stop if n_h == 0 else (e + hard * dist if hard else np.inf)
        if fill == "wide" and stop == base: t = e + wide * dist
        if o[i] >= t: return out(o[i], i, "stop")
        if h[i] >= t: return out(t if fill == "at" else (t + h[i]) / 2, i, "stop")
        if not done and l[i] <= e - dist:
            f = min(e - dist, o[i]) * (1 + slip); pnl += (e - f) * .5 - fee * f * .5; led.append((t0, ts[i], .5)); q, done = .5, True
        if l[i] <= tgt: return out(min(tgt, o[i]), i, "target")
        best = min(best, l[i])
        if n_h and (hod[i] + 1) % (4 * n_h) == 0 and c[i] >= stop: pend = True
    return out(c[-1], len(o) - 1, "end")


def funding(ex, s):
    sys.path.insert(0, str(H.parents[1] / "round16/p2_crypto")); import lib
    f = lib.funding(ex, s)
    if f is None or not len(f): return None
    i = pd.DatetimeIndex(f.index); i = i if i.tz is not None else i.tz_localize("UTC")
    return i.as_unit("ns").asi8, f.to_numpy(float)


def trades(mode):
    R17 = H.parents[1] / "round17/listing/out"
    t = pd.read_parquet(R17 / "design_v0.parquet")
    if mode == "sealed":
        assert (H / "FREEZE.md").exists()
        t = pd.concat([t, pd.read_parquet(R17 / "final_v0.parquet")]).drop_duplicates(["sym", "time"]); return t[t.time >= CUT].reset_index(drop=True)
    return t[t.time < CUT - pd.Timedelta(days=62)].reset_index(drop=True)


def dd(T, R):
    s = (R * .0025).groupby(T.exit).sum().sort_index().cumsum(); return (s.cummax().clip(lower=0) - s).max() * 100


if __name__ == "__main__":
    mode = sys.argv[1]; t = trades(mode); rec = []; miss = 0; names = list(VERS) if mode == "design" else [x.strip() for x in open(H / "FROZEN_STOPS.txt")]
    for r in t.itertuples():
        x = pp.load(r.sym, "15m", r.exchange)
        if mode == "design": x = x[x.index < CUT]
        y = x.iloc[x.index.searchsorted(r.time):][: 96 * 61]
        if not len(y) or y.index[0] != r.time: miss += 1; continue
        dn = y.index.floor("D"); d = (*(y[k].to_numpy(float) for k in ("open", "high", "low", "close")), (dn - dn[0]).days.to_numpy(), (y.index.hour * 4 + y.index.minute // 15).to_numpy(), y.index.as_unit("ns").asi8)
        z = dict(sym=r.sym, time=r.time, ex=r.exchange, R_frozen=r.R); fu = funding(r.exchange, r.sym)
        for nm in names:
            R, i, why = walk(d, r.dist, FEE[r.exchange], SLIP[r.cls], VERS[nm], fund=fu); z[nm] = R
            z["2x " + nm] = walk(d, r.dist, FEE[r.exchange], SLIP[r.cls], VERS[nm], 2.0, fu)[0]
            if nm == names[0]: z["why"], z["exit"] = why, y.index[i].floor("D")
        rec.append(z)
    T = pd.DataFrame(rec); T.to_parquet(H / f"cache/stops_{mode}.parquet"); yrs = (T.time.max() - T.time.min()).days / 365.25; rows = []
    base = T[names[0]]
    for nm in names:
        v = T[nm]; c = v - base; q = T.time.dt.quarter % 2 == 1; wk = c.groupby(T.time.dt.to_period("M")).sum()
        rows.append(dict(version=nm, n=len(v), win=(v > 0).mean() * 100, R=v.mean(), PF=v[v > 0].sum() / -v[v < 0].sum(), R2x=T["2x " + nm].mean(), R_year=v.sum() / yrs, worst=v.min(), p5=v.quantile(.05), dd=dd(T, v),
                         gain=c.mean(), t_month=wk.mean() / wk.std() * len(wk) ** .5 if c.any() else 0, odd=c[q].mean(), even=c[~q].mean(), no_best10=c.drop(c.nlargest(10).index).mean(), **{str(y): c[T.time.dt.year == y].mean() for y in sorted(T.time.dt.year.unique())}))
    o = pd.DataFrame(rows); o.to_csv(H / f"out/stops_{mode}.csv", index=False)
    print(f"{mode}: {len(T)} trades, {miss} without 15m bars; frozen daily walker {T.R_frozen.mean():+.3f}R, corr {T.R_frozen.corr(base):.3f}")
    print(o.iloc[:, :11].round(3).to_string(index=False)); print(o[["version"] + list(o.columns[10:])].round(3).to_string(index=False))
