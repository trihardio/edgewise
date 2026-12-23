"""Second scorer for the market forecasts, written from PREREG.md; it imports nothing from the study or the app.

    python score.py            rebuild every family and span on the test years, compare with the stored rows and figures
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

R = Path(__file__).resolve().parents[4]
OUT = R / "data/results/research/horizons"
PX = R / "data/cache/brief/week_daily.parquet"
Q = [.1, .25, .5, .75, .9]
FAM = {"equity": "ES NQ RTY STOXX50 DAX FTSE NIKKEI HSI SHANGHAI KOSPI NIFTY IHSG EEM", "rates": "US3M US5Y US10Y US30Y",
       "fx": "DXY EURUSD GBPUSD USDJPY AUDUSD USDCNY USDIDR", "commodity": "XAU XAG COPPER WTI BRENT NATGAS", "crypto": "BTC ETH SOL"}
H = {"1d": (1, 1), "1w": (5, 7), "1m": (21, 30), "3m": (63, 91), "1y": (252, 365), "3y": (756, 1095)}
START = {"crypto": 2020}


def prices():
    """Cached closes; the newest bar goes when its session was still open at the download (20:25 UTC on 23 December)."""
    px = pd.read_parquet(PX)
    at = pd.Timestamp(PX.stat().st_mtime, unit="s")
    closed_early = {"NIKKEI": 7, "HSI": 9, "SHANGHAI": 8, "KOSPI": 7, "NIFTY": 11, "IHSG": 10, "STOXX50": 17, "DAX": 17, "FTSE": 17,
                    "USDIDR": 0, "USDCNY": 0}
    for k in px:
        d = px[k].last_valid_index()
        shut = closed_early.get(k, 22 if k in ("ES", "NQ", "RTY", "EEM", "VIX", "US3M", "US5Y", "US10Y", "US30Y") else 29)
        if d is not None and at < d + pd.Timedelta(hours=shut):
            px.loc[d, k] = np.nan
    return px


def ewvar(r2, decay, least):
    """Exponential average with weights decay**age over the days seen so far."""
    num = den = 0.0
    out = np.full(len(r2), np.nan)
    for i, v in enumerate(r2):
        if np.isfinite(v):
            num, den = num * decay + v, den * decay + 1
            if i >= least:
                out[i] = num / den
    return out


def table(px, fam, h, step):
    slope, vix = (px.US10Y - px.US3M).dropna(), np.log(px.VIX.dropna())
    out = []
    for k in FAM[fam].split():
        s = px[k].dropna()
        x = s[s.index >= "1962"] if fam == "rates" else np.log(s)
        v, r2, n = x.to_numpy(), np.r_[np.nan, np.diff(x.to_numpy()) ** 2], len(x)
        d = pd.DataFrame({"key": k, "date": x.index, "x": v})
        d["y"] = np.r_[v[h:] - v[:-h], np.full(min(h, n), np.nan)][:n] if n > h else np.nan
        d["end"] = pd.Series(np.r_[x.index[h:].to_numpy(), np.full(min(h, n), np.datetime64("NaT"), "datetime64[ns]")][:n])
        d["fast"], d["medium"], d["slow"] = ewvar(r2, .94, 20), ewvar(r2, .5 ** (1 / 63), 60), ewvar(r2, .5 ** (1 / 756), 120)
        c = np.nancumsum(r2) / np.maximum(np.arange(n), 1)
        d["all"] = np.where(np.arange(n) >= 120, c, np.nan)
        m, y = (30, 365) if fam == "crypto" else (21, 252)
        day = np.sqrt(d.slow)
        for name, lag in (("r1m", m), ("r3m", 3 * m), ("r12m", y), ("r5y", 5 * y)):
            d[name] = d.x.diff(lag) / (day * np.sqrt(lag))
        d["d200"] = (d.x - d.x.rolling(200).mean()) / (day * np.sqrt(200))
        d["vol"] = .5 * np.log(d.fast / d.slow)
        for name, z in (("slope", slope), ("vix", vix)):  # yesterday's US close at the latest
            j = z.index.searchsorted(x.index.to_numpy(), side="left") - 1
            d[name] = np.where(j >= 0, z.to_numpy()[np.maximum(j, 0)], np.nan)
        for name in ("r1m", "r3m", "r12m", "r5y", "d200", "vol", "slope"):
            d[name] = d[name].clip(-6, 6)
        out.append(d.iloc[::step].dropna(subset=["fast", "medium", "slow"]))
    return pd.concat(out, ignore_index=True)


def size(d, h, mix):
    a, b, rest = mix
    return pd.Series(1., d.index) if rest == "none" else np.sqrt(h * (a * d.fast + b * d.medium + (1 - a - b) * d[rest]))


def ranges(d, sig, h, step, k, y0, lag="end"):
    """Five points a row; before each January only outcomes already finished feed the quantiles."""
    z, q = d.y / sig, np.full((len(d), 5), np.nan)
    for yr in range(y0, 2027):
        old = (d[lag] < f"{yr}-01-01") & z.notna()
        for key, g in d[d.date.dt.year == yr].groupby("key"):
            mine = z[old & (d.key == key)]
            n = len(mine) * min(step, h) / h
            fq = np.quantile(z[old], Q)
            own = np.quantile(mine, Q) if len(mine) >= 30 else None
            w = fq if own is None else (n * own + k * fq) / (n + k)
            q[g.index] = np.outer(sig[g.index], w)
    return q


def loss(y, q):
    e = y[:, None] - q
    return np.where(e > 0, np.array(Q) * e, (np.array(Q) - 1) * e).mean(1)


COLS = ["r1m", "r3m", "r12m", "d200", "r5y", "vol", "slope", "vix"]


def updown(d, h, step, y0):
    base, mod = np.full(len(d), np.nan), np.full(len(d), np.nan)
    X = d[COLS].to_numpy(float)
    up = (d.y > 0).to_numpy(float)
    for yr in range(y0, 2027):
        old, now = ((d.end < f"{yr}-01-01") & d.y.notna()).to_numpy(), (d.date.dt.year == yr).to_numpy()
        fam = up[old].mean()
        for key in d.key[now].unique():
            me = (d.key == key).to_numpy()
            n = (old & me).sum() * min(step, h) / h
            own = up[old & me].mean() if (old & me).any() else fam
            base[now & me] = (own * n + fam * 10) / (n + 10)
        mu, sd = np.nanmean(X[old], 0), np.nanstd(X[old], 0) + 1e-9
        Z = np.nan_to_num((X - mu) / sd).clip(-4, 4)
        A, t = np.c_[np.ones(old.sum()), Z[old]], up[old]

        def f(b):
            p = 1 / (1 + np.exp(-A @ b))
            return -np.mean(t * np.log(p + 1e-12) + (1 - t) * np.log(1 - p + 1e-12)) + .05 * b[1:] @ b[1:], A.T @ (p - t) / len(t) + .1 * np.r_[0, b[1:]]
        b = minimize(f, np.zeros(A.shape[1]), jac=True, method="BFGS").x
        mod[now] = .5 / (1 + np.exp(-(b[0] + Z[now] @ b[1:]))) + base[now] / 2
    return base, mod


def boot(date, v, days, runs=4000, seed=11):
    """5% and 95% points of the mean: circular blocks of `days` calendar days with random starts, whole dates together."""
    g = pd.Series(v).groupby(pd.DatetimeIndex(date)).agg(["sum", "size"])
    t = ((g.index - g.index[0]).days).to_numpy()
    span, rng = t[-1] + 1, np.random.default_rng(seed)
    grid = np.zeros((2, span))
    grid[0, t], grid[1, t] = g["sum"], g["size"]
    cs = np.c_[np.zeros(2), np.cumsum(np.c_[grid, grid], 1)]
    size, m = int(min(days, span)), int(np.ceil(span / min(days, span)))
    st = rng.integers(0, span, (runs, m))
    s = (cs[:, st + size] - cs[:, st]).sum(2)
    r = s[0] / s[1]
    return np.quantile(r, .05), np.quantile(r, .95), (r <= 0).mean()


def main(want):
    px, picks = prices(), json.loads((OUT / "markets_choice.json").read_text())
    ref = pd.read_csv(OUT / "markets_test.csv").set_index(["family", "span"])
    print("fam span n(n) g0(theirs)[90%] g1(theirs)[90%] held(theirs) hit(theirs) up base | brier(theirs)[lo hi] hit-past hit-side | maxdiff q, mod")
    for fam in FAM:
        for sp, hs in H.items():
            if want and f"{fam}:{sp}" not in want:
                continue
            h = hs[fam == "crypto"]
            step = 1 if h == 1 else 5 if h <= 30 else 10
            y0, c = START.get(fam, 2013), picks[f"{fam}:{sp}"]
            d = table(px, fam, h, step)
            q = ranges(d, size(d, h, c["mix"]), h, step, c["k"], y0)
            q0 = ranges(d, pd.Series(1., d.index), h, step, 0, y0)
            q1 = ranges(d, np.sqrt(h * d.fast), h, step, 0, y0)
            base, mod = updown(d, h, step, y0)
            ok = ((d.date.dt.year >= y0) & d.y.notna()).to_numpy() & np.isfinite(q[:, 0]) & np.isfinite(q1[:, 0])
            y, dt = d.y.to_numpy()[ok], d.date[ok]
            L, L0, L1 = (loss(y, a[ok]) for a in (q, q0, q1))
            days = max(30, h * (1 if fam == "crypto" else 1.4))
            b0, b1 = boot(dt, L0 - L, days), boot(dt, L1 - L, days)
            u, bs, md = y > 0, base[ok], mod[ok]
            held = 100 * ((y >= q[ok, 0]) & (y <= q[ok, 4])).mean()
            br = (bs - u) ** 2 - (md - u) ** 2
            bb = boot(dt, br, days)
            hit = (md > .5) == u
            side = u if u.mean() > .5 else ~u
            hp, hs_ = boot(dt, hit * 1. - ((bs > .5) == u), days), boot(dt, hit * 1. - side, days)
            o = pd.read_parquet(OUT / f"markets_test_{fam}_{sp}.parquet")
            me = pd.DataFrame({"key": d.key, "date": d.date, "mm": mod, **{f"p{i}": q[:, i] for i in range(5)}})[ok]
            j = o.merge(me, on=["key", "date"])
            dq = max((j[f"q{i}"] - j[f"p{i}"]).abs().max() for i in range(5))
            t = ref.loc[(fam, sp)]
            g = [100 * (1 - L.mean() / a.mean()) for a in (L0, L1)]
            iv = [f"[{100 * b[0] / a.mean():.2f} {100 * b[1] / a.mean():.2f}]" for b, a in ((b0, L0), (b1, L1))]
            print(f"{fam[:5]} {sp} {ok.sum()}({t.n}/{len(j)}) {g[0]:.2f}({t.gain_B0:.2f}){iv[0]} {g[1]:.2f}({t.gain_B1:.2f}){iv[1]} "
                  f"{held:.1f}({t.held:.1f}) {100 * hit.mean():.2f}({t.hit:.2f}) {100 * u.mean():.2f} {100 * ((bs > .5) == u).mean():.2f} | "
                  f"{100 * br.mean() / ((bs - u) ** 2).mean():.2f}({t.brier_gain:.2f}){'+' if bb[0] > 0 else '-'}{'+' if t.brier_lo else '-'} "
                  f"[{100 * hp[0]:.1f} {100 * hp[1]:.1f}] [{100 * hs_[0]:.1f} {100 * hs_[1]:.1f}] | {dq:.1e} {(j['mod'] - j.mm).abs().max():.1e}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
