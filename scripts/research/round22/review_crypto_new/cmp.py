from eng import *
z2 = np.load(D / "labW.npz"); li = pd.DatetimeIndex(z2["idx"]); W = pd.DataFrame(z2["W"].astype(float), li, z2["cols"])
p = np.load(ROOT / "scripts/research/round22/crypto_new/data/panel.npz"); pi = pd.DatetimeIndex(p["idx"]); g = lambda k: pd.DataFrame(p[k], pi, p["cols"]).reindex(li)
Lr, Lf, Ls, Lm = g("ret").fillna(0), g("fp").fillna(0), pd.Series(p["side"], p["cols"]), pd.Series(p["meme"], p["cols"])
Mr, Mf = pd.DataFrame(ret, idx, cols), pd.DataFrame(f, idx, cols); t0 = li >= "2024-01-01"
lab = (W * (Lr - Lf)).sum(axis=1)[t0]
wm = W.reindex(columns=cols).fillna(0); mr = Mr.reindex(li).fillna(0); mf = Mf.reindex(li).fillna(0)
mine = (wm * (mr - mf)).sum(axis=1)[t0]; print("lab weights, gross: lab prices", st(lab)); print("lab weights, gross: my prices ", st(mine))
print("  ret part diff by year", (((W * Lr).sum(axis=1) - (wm * mr).sum(axis=1))[t0]).groupby(li[t0].year).sum().mul(100).round(1).to_dict(), "funding diff", ((-(W * Lf).sum(axis=1) + (wm * mf).sum(axis=1))[t0]).groupby(li[t0].year).sum().mul(100).round(1).to_dict())
for d in ("2026-10-01", "2026-10-26", "2025-10-24", "2026-09-12"):
    x = pd.DataFrame(dict(w=W.loc[d], lr=Lr.loc[d], mr=mr.loc[d], lf=Lf.loc[d], mf=mf.loc[d])).fillna(0); x["dc"] = 100 * x.w * ((x.lr - x.lf) - (x.mr - x.mf)); print(d, round(x.dc.sum(), 3)); print(x.reindex(x.dc.abs().sort_values(ascending=False).index[:3]).round(4).to_string())
nm = np.isin(cols, list(Ls.index)); ls = Ls.reindex(cols).values; print("side differs", [(c, a, b) for c, a, b in zip(cols, ls, side) if np.isfinite(a) and abs(a - b) > 1e-9][:20])
