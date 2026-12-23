"""What the best 1% filings look like (mean rank of each fact among filings of the last 250 sessions, 0.5 = ordinary) and how the edge builds by session."""
from evm import *
p = np.load(D / "evm.npz"); r1, r2 = rel(p["acct21"]), rel(p["all21"]); g = np.isfinite(r1); RK = np.stack([pd.Series(X[g][:, q]).groupby(Y[g]).rank(pct=True).values for q in range(X.shape[1])], 1)
for t_, r in (("acct", r1[g]), ("all", r2[g])): z = np.nanmean(RK[r > .99], 0) - .5; o = np.argsort(-np.abs(z))[:26]; print(t_, " ".join(f"{nm[q]}:{z[q] + .5:.2f}" for q in o))
print("overlap of the two top lists", round(float(((r1 > .99) & (r2 > .99)).sum() / (r1 > .99).sum()), 2)); s = mc < 2e9
for t_, k in (("acct", (r1 > .99) & s), ("all", (r2 > .99) & s), ("both>.98", (r1 > .98) & (r2 > .98) & s), ("mean", (rel(np.nan_to_num(r1, nan=.5) + np.nan_to_num(r2, nan=.5)) > .99) & s & g)):
    print(t_, "n", k.sum(), {h: round(float(np.nanmean(np.clip(e[f'y{h}'][k], -1, 5))) * 100, 2) for h in (5, 21, 63, 126)}, "hs", round(float(np.median(e["hs"][k])) * 100, 2), "mc med $m", round(float(np.median(mc[k])) / 1e6), "dv med $k", round(float(np.nanmedian(e["dv"][k])) / 1e3), "share without Yahoo", round(float((SRC[j[k]] == 0).mean()), 2), "days", len(np.unique(a[k])))
    m = mo[np.minimum(a[k], T - 1)] % 12 + 1; print("   by month", {int(q): (int((m == q).sum()), round(float(np.nanmean(np.clip(e['y21'][k][m == q], -1, 5))) * 100, 1)) for q in range(1, 13) if (m == q).sum() > 10})
