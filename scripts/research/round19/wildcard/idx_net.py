"""IDX contagion network: neighbours = the 5 stocks whose residual returns moved most with yours in the past 120 days (monthly refresh).
Prints the average next-20-session return of the top tenth of each fact over all liquid stocks, and rank correlation, by era."""
import numpy as np, pandas as pd, pathlib, warnings; warnings.filterwarnings("ignore")
Z = np.load(pathlib.Path(__file__).resolve().parents[1] / "rescue_stocks/data/idx.npz"); day = pd.DatetimeIndex(Z["day"]); Cf, base, O = Z["Cf"].astype(float), Z["base"], Z["O"].astype(float)
Of = np.where(np.isfinite(O), O, Cf); r = np.zeros_like(Cf); r[1:] = Cf[1:] / Cf[:-1] - 1; r[~np.isfinite(r)] = 0; r = np.clip(r, -.35, .35); n, m = r.shape
mk = np.nanmean(np.where(base, r, np.nan), 1); mk = np.nan_to_num(mk); e = np.where(np.isfinite(Cf), r - mk[:, None], 0)
s0 = np.searchsorted(day, np.datetime64("2006-01-01")); cum = np.vstack([np.zeros(m), np.cumsum(e, 0)]); mom = lambda t, k: cum[t + 1] - cum[t + 1 - k]
rows = []; Nb = None
for t in range(s0, n - 1, 5):
    if Nb is None or (t - s0) % 20 == 0:
        w = e[t - 119:t + 1]; act = base[t] & ((w != 0).mean(0) > .7); ix = np.where(act)[0]
        if len(ix) < 30: continue
        c = np.corrcoef(w[:, ix].T); np.fill_diagonal(c, -1); o = np.argsort(-c, 1)[:, :5]; Nb = (ix, ix[o], np.take_along_axis(c, o, 1))
    ix, nb, cc = Nb; k = base[t, ix]; f = {}
    for h in (1, 5, 20):
        a = mom(t, h); N = (a[nb] * np.clip(cc, 0, 1)).sum(1) / np.clip(cc, 0, 1).sum(1).clip(.01); f[f"nb{h}"] = N; f[f"gap{h}"] = N * np.clip(cc.mean(1) * 1.5, 0, 1) - a[ix]; f[f"own{h}"] = a[ix]
    f["tight"] = cc.mean(1); f["nb5&lag"] = np.where(mom(t, 5)[ix] < .02, f["nb5"], -1); f["nb20&lag"] = np.where(mom(t, 20)[ix] < .03, f["nb20"], -1)
    for H in (5, 20):
        z = min(n - 1, t + 1 + H); y = np.clip(Of[z, ix] / Of[t + 1, ix] - 1, -.7, 2); y[~k | ~np.isfinite(y)] = np.nan; y = y - np.nanmean(y); g = np.isfinite(y)
        if g.sum() < 30: continue
        for q, v in f.items():
            u = v[g]; top = u >= np.quantile(u, .9); rows.append((day[t].year, H, q, y[g][top].mean(), np.corrcoef(pd.Series(u).rank(), pd.Series(y[g]).rank())[0, 1]))
d = pd.DataFrame(rows, columns="y H f top ic".split()); d["era"] = pd.cut(d.y, [2005, 2012, 2018, 2022, 2024, 2026], labels=["06-12", "13-18", "19-22", "23-24", "25-26"])
a = d.pivot_table(index=["H", "f"], columns="era", values="top", observed=True) * 100; a["ic"] = d.groupby(["H", "f"]).ic.mean(); a["t"] = d.groupby(["H", "f"]).top.apply(lambda x: x.mean() / x.std() * np.sqrt(len(x) / 1)); print(a.round(2).to_string())
