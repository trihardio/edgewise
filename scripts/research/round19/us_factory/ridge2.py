"""Insider Scorecard: every open-market insider purchase is scored by a ridge fitted each January on earlier years only; the best 5% and 10% are bought at the next open.
No version is chosen: the book is the plain average of the 12 settings (hold 3/5/10 x top 5/10% x 5/10 slots), so there is nothing to select in hindsight."""
from sim import *
import itertools, sys
f = pd.read_parquet(D / "fe.parquet").sort_values("k"); f = f[(f.p >= 2) & ~(f.dv20 < 2e5) & (f.val30 > 5e4) & (f.mc < 5e9) & (f.nod >= 1)].copy(); f["pm"] = f.val30 / f.mc
cat = duckdb.sql(f"select cik, form, fd::date d from '{D}/cat.parquet' where form in ('424B1','424B3','424B4','424B5','EFFECT','S-3','S-1','10-Q','10-K','8-K','SC 13D','SC 13D/A')").df(); cat["j"] = np.searchsorted(ciks, cat.cik); cat["k"] = np.searchsorted(days, cat.d.values.astype("datetime64[D]"), side="right")
def near(forms, back):
    g = {j: np.sort(v.k.values) for j, v in cat[cat.form.isin(forms)].groupby("j")}; z0 = np.array([]); return np.array([np.searchsorted(g.get(j, z0), k, side="right") > np.searchsorted(g.get(j, z0), k - back) for j, k in zip(f.j, f.k)]) * 1.
IW = np.log1p(etf("IWM")); cI = np.r_[0, np.cumsum(IW)]; nev = pd.Series(1, f.k).groupby(level=0).sum().reindex(range(T)).fillna(0).rolling(10).sum(); nev = np.log1p(nev) - np.log1p(nev.rolling(250, min_periods=60).mean())
l = lambda x: np.log(x.clip(lower=1e-9)); sm3 = ((f.nod >= 3) & (f.mc < 1e9)) * 1.
F = pd.DataFrame({"pm": l(f.pm), "mc": l(f.mc), "val": l(f.val30), "nod": f.nod.clip(1, 6), "nins": l(f.nins), "noff": f.noff.clip(0, 4), "fresh": (f.fresh > 250) * 1., "ceo": f.ceo * 1., "ten": f.ten * 1., "gap": f.gap.clip(-.1, .1), "gapa": f.gap.clip(-.1, .1).abs(), "m21": f.m21.clip(-.5, .5), "m126": f.m126.clip(-.7, 1), "m252": f.m252.clip(-.8, 1.5), "sd": l(f.sd60).fillna(-3.5), "hc": l(f.hc.clip(1e-4, 10)), "lag": f.lagd.clip(0, 5), "p": l(f.p), "nodpm": f.nod.clip(1, 6) * l(f.pm), "sm3": sm3, "fr3": ((f.nod >= 3) & (f.fresh > 250)) * 1.,
  "offer": near(["424B1", "424B3", "424B4", "424B5"], 15), "reg": near(["EFFECT", "S-3", "S-1"], 40), "tenq": near(["10-Q", "10-K"], 10), "k8": near(["8-K"], 5), "d13": near(["SC 13D", "SC 13D/A"], 21), "iwm21": cI[f.k] - cI[np.maximum(f.k - 21, 0)], "breadth": nev.values[f.k - 1]}).fillna(0); names = list(F.columns); F = F.values
assert "sec" not in names; cost = 2 * cost_side(f); H, TOP, SL = (3, 5, 10), (.90, .95), (5, 10)
def score(h, y, lam=.02):
    q = np.full(len(f), np.nan)
    for Y in range(2013, 2027):
        s = np.flatnonzero(yr == Y)[0]; tr = np.asarray((f[f"x{h}"] < s) & (f[f"x{h}"] > 0)) & np.isfinite(y); te = np.asarray(f.y == Y); mu, sd = F[tr].mean(0), F[tr].std(0) + 1e-9; Z = (F[tr] - mu) / sd; ym = y[tr].mean(); b = np.linalg.solve(Z.T @ Z + lam * len(Z) * np.eye(Z.shape[1]), Z.T @ (y[tr] - ym)); pt = np.sort(Z @ b); q[te] = np.searchsorted(pt, (F[te] - mu) / sd @ b) / len(pt)
    return q, b
a = np.flatnonzero(yr == 2013)[0]; d = pd.DatetimeIndex(days[a:])
def book(Q, **k): return pd.DataFrame({(h, t, s): sim(cool(f.assign(q=Q[h])[Q[h] >= t]), h, s, rank="q", a=a, **k) for h in H for t in TOP for s in SL})
if __name__ == "__main__":
    Q = {}
    for h in H:
        y = np.asarray(f[f"a{h}"].clip(-.3, .5) - cost); Q[h], b = score(h, y); o = np.isfinite(Q[h]) & np.isfinite(y); print(h, "IC", round(pd.Series(Q[h][o]).corr(pd.Series(y[o]), method="spearman"), 3), "net alpha by bucket", [round(100 * float(y[o & (Q[h] >= u) & (Q[h] < v)].mean()), 2) for u, v in ((0, .5), (.5, .8), (.8, .9), (.9, .95), (.95, 1.01))], [f"{names[i]} {100 * b[i]:.2f}" for i in np.argsort(-abs(b))[:9]])
    np.savez(D / "Q.npz", **{str(h): Q[h] for h in H}); B = book(Q); B.to_pickle(D / "ridge_B.pkl")
    for c in B: print(c, stats(B[c]))
    s = B.mean(axis=1); by = by_year(s); bst = max(by, key=by.get); print("BOOK", stats(s), by); print("2x cost", stats(book(Q, mult=2).mean(axis=1)), "| at the close instead of the open", stats(book(Q, late=True).mean(axis=1)), "| without", bst, stats(s[s.index.year != bst])); print("SPY", stats(pd.Series(etf("SPY")[a:], d)), "IWM", stats(pd.Series(etf("IWM")[a:], d)))
    rng = np.random.default_rng(1); r = [stats(book({h: np.where(np.isfinite(Q[h]), rng.permutation(np.where(np.isfinite(Q[h]), rng.random(len(f)), 0)), np.nan) for h in H}).mean(axis=1)) for _ in range(6)]; print("random insider buys, same count", r); s.rename("ret").rename_axis("date").round(6).to_csv(D / "ridge_book.csv")
