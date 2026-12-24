"""Blind rebuild of the three Green Days accounts, written from the lab's rule text before its lib.py, stag.py or accounts.py was opened."""
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; D = H / "data"; T = pd.read_csv(H / "books_table.csv", index_col=0); CASH = .04
OUT = {"twmain", "twtpex", "twpub", "phys", "grain", "farm", "carry", "carry3", "volopt", "calmnot", "cascade", "crashnet"}
HEDGED = {"flow1", "flow2", "flowv", "lean", "leanv", "leanokx", "listing1", "listing2", "unlock", "mlbook", "picker", "venue", "upgrade", "prize", "teamexit", "kick", "miner", "six", "shared", "reopen", "drain", "bounce", "asone", "lockup", "wshield", "sshield", "fasth", "paper", "tcarry"}
ACC = dict(greenest=dict(rec=("erc", "mv"), cap=dict(cr=.25, id=.40, us=.60), lev=2., us=1.), balanced=dict(rec=("erc", "mv", "eq", "sq"), cap=dict(cr=.25, id=.40, us=.60), lev=2., us=1.5), richest=dict(rec=("eq", "sq"), cap=dict(cr=.35, id=.35, us=.50), lev=3., us=1.5))


def erc(C):
    n = len(C); w = 1 / np.sqrt(np.diag(C))
    for _ in range(300):
        o = w.copy()
        for i in range(n): b = C[i] @ w - C[i, i] * w[i]; w[i] = (-b + np.sqrt(b * b + 4 * C[i, i] / n)) / (2 * C[i, i])
        if np.abs(w / o - 1).max() < 1e-7: break
    return w / w.sum()


def minvar(C):                                # long only, by dropping negatives until none is left (checked against the optimality condition)
    on = np.ones(len(C), bool)
    for _ in range(500):
        x = np.linalg.solve(C[np.ix_(on, on)], np.ones(on.sum())); w = np.zeros(len(C)); w[on] = x
        if (x < 0).any(): k = np.flatnonzero(on)[x.argmin()]; on[k] = False; continue
        g = C @ w; bad = (~on) & (g < 1 - 1e-9)
        if not bad.any(): break
        on[np.flatnonzero(bad)[g[bad].argmin()]] = True
    return w / w.sum()


def money_per_unit(ns, a): return np.array([max(T.g[n], 1e-9) / a["lev"] if T.pl[n] == "cr" else 1 / a["us"] if T.pl[n] == "us" else 1. for n in ns])


def fit(w, ns, a, book=.35, kick=.10):        # scale up until all money is used, clip at the caps, hand the rest to those with room
    c = money_per_unit(ns, a); m = w * c; pl = np.array([T.pl[n] for n in ns]); top = np.array([min(book, kick * c[i]) if n == "kick" else book for i, n in enumerate(ns)]); x = np.zeros(len(ns)); free = np.ones(len(ns), bool)
    for _ in range(200):
        left = 1 - x[~free].sum()
        if left <= 1e-9 or not free.any(): break
        y = x.copy(); y[free] = m[free] / m[free].sum() * left; hit = False
        over = free & (y > top + 1e-12)
        if over.any(): x[over] = top[over]; free &= ~over; hit = True
        else:
            for p in ("cr", "id", "us"):
                k = pl == p
                if y[k].sum() > a["cap"][p] + 1e-12 and (free & k).any():
                    room = a["cap"][p] - x[k & ~free].sum(); f = free & k; x[f] = m[f] / m[f].sum() * max(room, 0); free &= ~k; hit = True; break
        if not hit: x = y; break
    return x / c, x


def menu(h2, only, size):
    h = h2[[n for n in h2 if n in only]]; yrs = h.notna().sum() / 365; h = h.loc[:, yrs >= 1 - 1e-9]; yrs = yrs[h.columns]
    cash = pd.Series({n: 0. if T.pl[n] == "cr" else CASH for n in h}); mu = h.mean() * 365 - cash; sh = mu / (h.std() * 365 ** .5) * yrs / (yrs + 2); sh = sh[mu > 0].sort_values(ascending=False); wk = h[sh.index].resample("7D", origin=h.index[-1] + pd.Timedelta(days=1)).sum(min_count=5); K = wk.corr(min_periods=26).fillna(0); got = []
    for n in sh.index:
        if all(K.loc[n, g] <= .7 for g in got): got.append(n)
        if len(got) == size: break
    return got


def decide(h1, h2, a, pool, hedged, book=.35):
    res = []
    for only in (pool, pool & hedged):
        big = menu(h2, only, 45)
        for size in (12, 24, 45):
            ns = big[:size]; x = h2[ns].rolling(5).sum(); s = np.maximum(x.std().to_numpy() * 73 ** .5, .03); K = x.corr(min_periods=100).fillna(0).to_numpy() * .7; np.fill_diagonal(K, 1.); e, V = np.linalg.eigh(K); K = V @ np.diag(np.maximum(e, 1e-4)) @ V.T; C = K * np.outer(s, s)
            for r in a["rec"]:
                w = {"erc": lambda: erc(C), "mv": lambda: minvar(C), "eq": lambda: 1 / np.maximum(money_per_unit(ns, a), 1e-9), "sq": lambda: 1 / np.sqrt(s) / np.maximum(money_per_unit(ns, a), 1e-9)}[r](); res.append(pd.Series(fit(w, ns, a, book)[0], ns))
    return pd.concat(res, axis=1).reindex(sorted(pool)).fillna(0).mean(axis=1)


def months(R2, a, pool, hedged, book=.35, first="2021-02-01", last="2027-01-01"):
    o = {}
    for d in pd.date_range(first, last, freq="MS"): o[d] = decide(None, R2.loc[:min(d - pd.Timedelta(days=1), pd.Timestamp("2026-11-30") if d.year == 2027 else d)], a, pool, hedged, book)
    return pd.DataFrame(o).T


def run(R, W, a, start="2022-01-01", end="2026-11-30", cost=1, hold=12):
    U = W.rolling(hold).mean().loc[start:end]; x = R.reindex(pd.date_range(start, end))[W.columns].fillna(0); ns = list(W.columns); c = money_per_unit(ns, a); u = U.reindex(x.index, method="ffill"); r = (u * x).sum(axis=1); us = np.array([T.pl[n] == "us" for n in ns]); bor = (u.to_numpy()[:, us] * c[us]).sum(1) * (a["us"] - 1); r = r - bor * .055 / 365
    p = U.shift(1).fillna(0); dm = pd.DataFrame({q: ((U - p) * c)[[n for n in ns if T.pl[n] == q]].sum(axis=1).abs() for q in ("cr", "id", "us")}); f = cost * (.001 * (U - p).abs().sum(axis=1) + .001 * (dm.cr + dm.us) + .005 * dm.id); f.iloc[0] = 0
    r.loc[f.index] -= f; return r


def green(r):
    m = (1 + r).groupby([r.index.year, r.index.month]).prod() - 1; w = (1 + r).groupby((r.index - pd.Timestamp("2021-12-27")).days // 7).prod() - 1; y = (1 + r).groupby(r.index.year).prod() - 1; e = np.r_[1, np.cumprod(1 + r)]; k = r.index.year != y.idxmax()
    return dict(yr=100 * (e[-1] ** (365 / len(r)) - 1), sr=r.mean() / r.std() * 365 ** .5, srw=w.mean() / w.std() * 52.14 ** .5, srm=m.mean() / m.std() * 12 ** .5, dd=100 * (1 - e / np.maximum.accumulate(e)).max(), d=100 * (r > 0).mean(), w=100 * (w > 0).mean(), m=100 * (m > 0).mean(), worst=100 * r.min(), wm=100 * m.min(), exb=100 * ((1 + r[k]).prod() ** (365 / k.sum()) - 1), years=" ".join(f"{100*v:+.0f}" for v in y))


def show(tag, r): g = green(r); print(f"{tag:34s} " + " ".join(f"{k} {v:.1f}" if k not in ("sr", "srw", "srm") else f"{k} {v:.2f}" for k, v in g.items() if k != "years"), "|", g["years"], flush=True); return g


if __name__ == "__main__":
    P1, P2 = pd.read_parquet(D / "P1.parquet"), pd.read_parquet(D / "P2.parquet"); pool = set(P1) - OUT
    for n, a in ACC.items():
        W = months(P2, a, pool, HEDGED); W.to_pickle(D / f"W_blind_{n}.pkl")
        for c, R in ((1, P1), (2, P2)): r = run(R, W, a, cost=c); r.rename("ret").to_csv(D / f"blind_{n}_{c}x.csv", index_label="date"); show(f"blind {n} {c}x", r)
        L = pd.read_csv(H.parent / f"green_days/returns_{n}.csv", index_col=0, parse_dates=True).ret; show(f"lab file {n} 1x", L); print("   daily correlation with lab", round(float(np.corrcoef(run(P1, W, a), L)[0, 1]), 4)); u = W.iloc[-12:].mean(); print("   units Jan 2027", u.sort_values(ascending=False).head(14).round(3).to_dict(), "money used", round(float((u.to_numpy() * money_per_unit(list(u.index), a)).sum()), 3))
