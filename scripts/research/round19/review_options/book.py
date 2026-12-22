"""Independent rebuild, step 2: smiles, strikes, structure P&L (model fill and real-print fill), signal, book."""
import sys, pickle
from pathlib import Path
import numpy as np, pandas as pd
from extract import black, iv
from scipy.special import ndtr
R = Path(__file__).resolve().parent; D = R.parent / "options/data"; Y = 365.0; U = "UTC"
LONG = [("STR", 7), ("STR", 14), ("STR", 21), ("STR", 28), ("STR", 42), ("SG", 14), ("SG", 28)]
SHORT = [("PS", 7), ("PS", 14), ("PS", 28), ("IC", 7), ("IC", 14), ("IB", 7)]
LEGS = {"STR": [(1, .5, 1), (-1, .5, 1)], "SG": [(1, .25, 1), (-1, .25, 1)], "PS": [(-1, .3, -1), (-1, .1, 1)],
        "IC": [(-1, .3, -1), (-1, .1, 1), (1, .3, -1), (1, .1, 1)], "IB": [(-1, .5, -1), (-1, .1, 1), (1, .5, -1), (1, .1, 1)]}  # cp, delta, side
ERA = {2019: 2, 2020: 1.75, 2021: 1.5, 2022: 1.3, 2023: 1.1}

def half(ad, T, yr):  # live quotes of 22 Dec 2026, bp of index, widened for the early years
    h = 5.0 if ad > .28 else 4.5 if ad > .15 else (2.0 if T <= 9 else 3.0 if T <= 32 else 5.0)
    return h * 1e-4 * ERA.get(yr, 1)

def smile(g, tau0):  # g: prints before the fill. returns basis, coefs, x range
    S = g.S.values; K = g.K.values; cp = g.cp.values; ty = g.ty.values; w0 = np.exp(g.h.values / 8.0)
    best = None
    for b in np.linspace(-.01, .05, 25) * tau0 / (28 / Y) if len(set(cp)) > 1 and len(g) > 12 else [0.0]:
        F = S * np.exp(b); s = iv(g.close.values, F, K, ty, cp); x = np.log(K / F) / np.sqrt(tau0)
        k = np.isfinite(s) & (np.abs(x) < 2.0)
        if k.sum() < 4: continue
        X = np.c_[np.ones(k.sum()), x[k], x[k] ** 2]; y = s[k]; w = w0[k].copy(); lam = np.diag([0, 1e-3, 1e-2]) * w.sum()
        for _ in range(6):
            c = np.linalg.solve(X.T @ (X * w[:, None]) + lam, X.T @ (w * y)); r = np.abs(y - X @ c); w = w0[k] / np.maximum(r, .01)
        e = (w0[k] * r).sum() / w0[k].sum() + .02 * (k.sum() < .8 * len(g))
        if best is None or e < best[0]: best = (e, b, c, np.quantile(x[k], .02), np.quantile(x[k], .98), k.sum())
    return best
def vol(m, F, K, tau):
    x = np.clip(np.log(K / F) / np.sqrt(tau), m[3], m[4]); return np.clip(m[2][0] + m[2][1] * x + m[2][2] * x * x, .1, 4)

def legs(coin):
    w = pd.concat([pd.read_parquet(R / f"data/win_{coin}{x}.parquet") for x in ("", "_open")]); P = pd.read_parquet(D / f"perp_{coin}.parquet").perp; X = pd.read_parquet(D / f"delivery_{coin}.parquet").delivery
    w = w[w.fri >= "2019-06-28"]; n = P.reindex(w.t + pd.Timedelta(hours=1)).values; w["S"] = (w.S1 + np.where(np.isfinite(n), n, w.S1)) / 2
    I = pd.read_parquet(D / f"inst_{coin}.parquet"); o = pd.read_parquet(R / f"data/inst_open_{coin}.parquet").rename(columns={"e": "exp"}); o["cre"] = pd.to_datetime(o.creation_timestamp, unit="ms", utc=True); I = pd.concat([I[I.exp < "2026-12-23"], o]); NOW = pd.Timestamp("2026-12-22 08:00", tz="UTC"); I = I[I.exp.dt.day_of_week == 4]; IG = dict(tuple(I.groupby("exp"))); out = []
    for fri, g in w.groupby("fri"):
        t = fri + pd.Timedelta(hours=12); S0 = P.get(t, np.nan); exps = {}
        if not np.isfinite(S0): continue
        for e, q in g.groupby("exp"):
            if e in IG and (IG[e].cre <= t).any() and (e in X.index or e > NOW): exps[(e - fri).days] = (e, q)
        cache = {}
        for kind, T in LONG + SHORT:
            c = [T] if T in (7, 14) and T in exps else [] if T in (7, 14) else [d for d in exps if abs(d - T) <= 7]
            if not c: continue
            d = min(c, key=lambda z: (abs(z - T), z)); e, q = exps[d]; xe = X.get(e, np.nan); tau = (e - t).total_seconds() / 86400 / Y
            if d not in cache:
                pre = q[(q.h >= 0) & (q.h < 12)]; pre = pre if len(pre) >= 12 else q[q.h < 12]
                m = smile(pre, tau) if len(pre) >= 5 else None
                ii = IG[e]; cache[d] = (m, np.sort(ii[ii.cre <= t].strike.unique()))
            m, Ks = cache[d]
            if m is None: continue
            F = S0 * np.exp(m[1]); sv = vol(m, F, Ks, tau); rec = []; post = q[(q.h >= 12) & (q.h < 20)]; pf = 0.0; ok = True; used = {}
            for cp, dl, sd in LEGS[kind]:
                sq = sv * np.sqrt(tau); ad = ndtr(cp * (np.log(F / Ks) / sq + sq / 2))
                j = int(np.argmin(np.abs(ad - dl))); K = Ks[j]
                if dl == .5 and kind in ("STR", "IB"): K = used.setdefault("atm", K); j = int(np.where(Ks == K)[0][0])
                p = float(black(F, K, tau, sv[j], cp)); pay = np.nan if np.isnan(xe) else max(cp * (xe - K), 0)
                hs = min(half(ad[j], d, fri.year), .5 * max(p, 1e-4)); fee = min(3e-4, .125 * p); dv = 0. if np.isnan(xe) else min(1.5e-4 * xe, .125 * pay) / S0
                rec.append((cp, K, sd, float(sv[j]), p, hs, fee, dv, pay / S0, float(ad[j])))
                # real print after the fill time: buys pay the hour's high, sells get the hour's low
                z = post[post.cp == cp]; hit = None
                if len(z):
                    sF = z.S.values * np.exp(m[1]); zz = vol(m, sF, z.K.values, tau) * np.sqrt(tau); a = ndtr(cp * (np.log(sF / z.K.values) / zz + zz / 2))
                    tol = .10 if dl > .2 else .05; near = np.abs(a - dl)
                    if near.min() <= tol: i = int(np.argmin(near + .004 * (z.h.values - 12))); hit = z.iloc[i]
                if hit is None: ok = False
                else:
                    pp = hit.high if sd > 0 else hit.low; py = np.nan if np.isnan(xe) else max(cp * (xe - hit.K), 0) / hit.S
                    pf += sd * (py - pp) - min(3e-4, .125 * pp) - min(1.5e-4 * xe / hit.S, .125 * py)
            if len({(a[0], a[1]) for a in rec}) < len(rec): continue
            out.append(dict(c=coin, fri=fri, t=t, exp=e, k=kind, T=T, d=d, S0=S0, b=m[1], legs=rec, n=m[5], err=m[0], print_pnl=pf if ok else np.nan))
    return pd.DataFrame(out)

def signal(coin):
    dv = pd.read_parquet(D / f"dvol_{coin}.parquet").dvol; dv = dv[dv.index.hour == 8]; dv.index = dv.index.normalize()
    a = pd.read_parquet(R / f"data/atm_{coin}.parquet").dropna(); a["d"] = (a.exp - a.day).dt.total_seconds() / 86400 - .5; r = {}
    for day, g in a.groupby("day"):
        g = g.sort_values("d"); tv = g.iv ** 2 * g.d; x = min(max(30, g.d.min()), g.d.max()); r[day] = np.sqrt(np.interp(x, g.d, tv) / x) * 100
    r = pd.Series(r) / .95; r.index = r.index + pd.Timedelta(days=1)
    s = pd.concat([r[r.index < dv.index[0]], dv]); s = s.reindex(pd.date_range(s.index[0], s.index[-1], tz=U)).ffill(limit=5)
    rk = lambda n: s.rolling(f"{n}D", min_periods=90).apply(lambda v: ((v < v[-1]).sum() + ((v == v[-1]).sum() + 1) / 2) / len(v), raw=True)
    return s, (rk(365) + rk(180)) / 2

if __name__ == "__main__":
    O = {c: legs(c) for c in ["BTC", "ETH"]}; pickle.dump((O, {c: signal(c) for c in O}), open(R / "data/mine.pkl", "wb"))
    for c in O: print(c, len(O[c]), O[c].groupby("k").size().to_dict(), O[c].err.median())
