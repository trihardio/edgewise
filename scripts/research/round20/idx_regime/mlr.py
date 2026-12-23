"""Learned dial: each January fit on everything before, three ways (ridge, ridge with pair products, 150 nearest past days), target = next 20 sessions of the traded asset. Then the forecast's rank against its own past three years sets the size."""
from rot import *
F, Y, cash, idx, R, B, on, off = setup(); X = F.X; V = R.drop(columns=["flow", "flow60"]).fillna(.5) - .5; n0 = np.searchsorted(idx, pd.Timestamp("2003-06-01")); nm = list(V.columns)
PR = [("br50", c) for c in ("y60", "idr60", "rv", "vix", "eem", "x60")] + [("x200", c) for c in ("y60", "idr60", "rv")]; V2 = V.copy()
for a_, b_ in PR: V2[a_ + "*" + b_] = V[a_] * V[b_] * 2
LOC = ["br50", "br200", "nhnl", "x200", "y60", "spr200", "idr60", "rv"]
A = {"IHSG": (X.pct_change().fillna(0), .006, 2008), "next100": (F.bs, .008, 2008), "ungated leaders": (pd.read_parquet(D / "gate1_10_ret.parquet")["none"].astype(float).reindex(idx).fillna(0), .007, 2011), "trend+rescue": (B[["trend", "rescue"]].mean(axis=1).fillna(0), .007, 2012)}
def ridge(x, y, lam): m = x.mean(0); return np.linalg.solve((x - m).T @ (x - m) + lam * len(x) * np.eye(x.shape[1]), (x - m).T @ (y - y.mean())), y.mean(), m
for n, (r, c, y0) in A.items():
    fw = ((1 + r).cumprod().shift(-22) / (1 + r).cumprod().shift(-2) - 1).to_numpy(); s0 = max(n0, int(np.argmax(r.to_numpy() != 0))); P_ = {k: pd.Series(np.nan, idx) for k in ("ridge", "ridge local", "ridge pairs", "neighbours")}
    for y in range(y0 - 2, 2027):
        i1 = np.searchsorted(idx, pd.Timestamp(f"{y}-01-01")); i2 = np.searchsorted(idx, pd.Timestamp(f"{y + 1}-01-01")); tr = np.arange(s0, i1 - 23, 3)
        if len(tr) < 150: continue
        for k, M, lam in (("ridge", V, .1), ("ridge local", V[LOC], .1), ("ridge pairs", V2, .2)): x = M.to_numpy(float); w, m, mu = ridge(x[tr], fw[tr], lam); P_[k].iloc[i1:i2] = (x[i1:i2] - mu) @ w + m
        x = V[LOC].to_numpy(float); d = ((x[i1:i2, None, :] - x[None, tr, :]) ** 2).sum(-1); P_["neighbours"].iloc[i1:i2] = fw[tr][np.argsort(d, 1)[:, :min(150, len(tr) // 4)]].mean(1)
    b = r[str(y0):]; print("==", line(n, b)); print("  ", line("50/200", rot((X.rolling(50).mean() > X.rolling(200).mean()) * 1., r, cash, "cash", 0., side_on=c)[str(y0):]))
    for k, p in P_.items():
        q = p.rolling(750, min_periods=200).rank(pct=True); f20 = pd.Series(fw, idx); ic = p[str(y0):].corr(f20[str(y0):], "spearman")
        for h, w in (("abs>0", size((p > 0) * 1., .2, .8)), ("rank", size(q, .3, .7))): z = rot(w, r, cash, "cash", 0., side_on=c)[str(y0):]; print("  ", line(f"{k} {h}", z), f"rank corr with next 20 days {ic:.2f} avg {w[str(y0):].mean():.2f}")
