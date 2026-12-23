"""Range claim rebuilt: python ranges.py <phase 0..> . Choices (mix, k) are read as frozen; everything else is mine."""
import json, sys
import numpy as np, pandas as pd
from data import load, adjusted, ROOT
Q = np.array([.1, .25, .5, .75, .9]); SP = {"1d": (1, 3), "1w": (5, 4), "1m": (21, 5), "3m": (63, 10)}
GONE_OK = {"TURI", "FREN", "MASA", "MFIN", "EDGE"}
def ew(r2, a, mn):  # weighted mean of squared moves, weights (1-a)^age, days without a price skipped by position
    return r2.ewm(alpha=a, min_periods=mn).mean()
def panel(delist=.1, sold=GONE_OK):
    w = load(("prev", "close", "volume")); x, c, last, p, first = adjusted(w); D = x.index
    hold = x.ffill(); lv = c.apply(pd.Series.last_valid_index)
    for k, d in lv[lv < D[-10]].items():
        if k not in sold: hold.loc[hold.index > d, k] += np.log(delist)
    r2 = x.diff()**2; hl = lambda n: 1 - .5**(1/n)
    v = {"fast": ew(r2, .06, 20), "medium": ew(r2, hl(63), 60), "slow": ew(r2, hl(756), 120), "all": r2.expanding(120).mean()}
    tr = w["volume"] > 0
    ok = tr & (tr.rolling(20, min_periods=20).sum() >= 5) & v["slow"].notna() & (v["slow"] > 0) & (v["fast"] > 0)
    v = {k: a.clip(lower=.005**2) for k, a in v.items()}
    fam = np.digitize(np.sqrt(v["slow"].to_numpy()), (.025, .04))
    return x, hold, v, ok, fam, c, tr, D
def pin(y, q):
    e = y[:, None] - q; return np.where(e >= 0, Q*e, (Q-1)*e).mean(1)
def forecast(yr_rows, z, s, date, end, key, neff, k, years):
    """Quantiles of finished standardised moves, own blended with group; refreshed each January."""
    out = np.full((len(z), 5), np.nan)
    for y in years:
        a, b = np.datetime64(f"{y}-01-01"), np.datetime64(f"{y+1}-01-01")
        past = np.isfinite(z) & (end < a); now = np.flatnonzero((date >= a) & (date < b))
        if past.sum() < 100 or not len(now): continue
        g = np.quantile(z[past], Q)
        if k >= 1e8: out[now] = g*s[now, None]; continue
        o = np.argsort(key[past], kind="stable"); zp, kp = z[past][o], key[past][o]
        u, st = np.unique(kp, return_index=True); en = np.r_[st[1:], len(kp)]; own = {m: zp[i:j] for m, i, j in zip(u, st, en)}
        for m in np.unique(key[now]):
            i = now[key[now] == m]; h = own.get(m, ()); n = len(h)*neff
            out[i] = (g if len(h) < 30 else (np.quantile(h, Q)*n + g*k)/(n+k))*s[i, None]
    return out
def frame(P, h, st, ph):
    x, hold, v, ok, fam, c, tr, D = P
    A = lambda f: f.to_numpy()[ph::st]
    i, j = np.nonzero(A(ok)); T = len(D); pos = np.arange(ph, T, st)[i]; e = pos + h; good = e < T
    H = hold.to_numpy(); y = np.full(len(i), np.nan); y[good] = H[e[good], j[good]] - H[pos[good], j[good]]
    y[np.abs(y) < 1e-9] = 0  # chained logs leave 1e-16 where the price is unchanged
    end = np.where(good, D.to_numpy()[np.minimum(e, T-1)], np.datetime64("NaT"))
    return {"y": y, "end": end, "date": D.to_numpy()[pos], "key": j, "fam": fam[pos, j], "pos": pos, "raw": c.to_numpy()[pos, j],
            "traded_end": np.where(good, tr.to_numpy()[np.minimum(e, T-1), j], False), **{k: A(a)[i, j] for k, a in v.items()}}
def boot(date, d, span, n=2000):
    s = pd.Series(d).groupby(date).agg(["sum", "size"]); b = (s.index - s.index[0]).days // max(span*1.4, 30); g = s.groupby(b).sum().to_numpy()
    k = np.random.default_rng(1).integers(0, len(g), (n, len(g))); m = g[k, 0].sum(1)/g[k, 1].sum(1); return np.quantile(m, .05), np.quantile(m, .95), len(g)
if __name__ == "__main__":
    ph = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    fit = json.load(open(ROOT/"config/horizons/idx_stock.json"))["families"]; P = panel(); FN = ["calm", "middle", "wild"]; T0 = np.datetime64("2024-07-01")
    for sp, (h, st) in SP.items():
        d = frame(P, h, st, ph); m0 = np.isfinite(d["y"]) & (d["date"] >= T0); L = [np.full(len(m0), np.nan) for _ in range(3)]; q0 = np.full((len(m0), 5), np.nan)
        for f, fn in enumerate(FN):
            i = np.flatnonzero(d["fam"] == f); g = {k: a[i] for k, a in d.items()}; a, b, rest = fit[fn]["spans"][sp]["mix"]; k = fit[fn]["spans"][sp]["k"]
            s = np.sqrt(h*(a*g["fast"] + b*g["medium"] + (1-a-b)*g[rest])); ne = min(st, h)/h
            for r, (sc, kk) in enumerate(((s, k), (np.ones(len(i)), 0), (np.sqrt(h*g["fast"]), 0))):
                q = forecast(None, g["y"]/sc, sc, g["date"], g["end"], g["key"], ne, kk, range(2024, 2027)); L[r][i] = pin(g["y"], q)
                if r == 0: q0[i] = q
        ok = m0 & np.isfinite(L[0]) & np.isfinite(L[1]) & np.isfinite(L[2]); y = d["y"][ok]; inn = (y >= q0[ok, 0]) & (y <= q0[ok, 4]); l = [a[ok] for a in L]
        yy = pd.DatetimeIndex(d["date"][ok]).year; raw = d["raw"][ok]; fam = d["fam"][ok]
        g0, g1 = boot(d["date"][ok], l[1]-l[0], h), boot(d["date"][ok], l[2]-l[0], h); hb = boot(d["date"][ok], inn.astype(float), h)
        pc = lambda m: round(100*inn[m].mean(), 1) if m.sum() else None
        print(f"{sp} ph{ph} n={ok.sum()} dates={len(np.unique(d['date'][ok]))} held={100*inn.mean():.2f} [{100*hb[0]:.1f},{100*hb[1]:.1f}] gB0={100*(1-l[0].mean()/l[1].mean()):.2f} lo{100*g0[0]/l[1].mean():.2f} gB1={100*(1-l[0].mean()/l[2].mean()):.2f} lo{100*g1[0]/l[2].mean():.2f}",
              "| fam", [pc(fam == f) for f in range(3)], "| yr", {int(a): pc(yy == a) for a in np.unique(yy)}, "| below", round(100*(y < q0[ok, 0]).mean(), 1), "above", round(100*(y > q0[ok, 4]).mean(), 1),
              "| Rp<=55", pc(raw <= 55), int((raw <= 55).sum()), "| no trade at end", pc(~d["traded_end"][ok]), flush=True)
