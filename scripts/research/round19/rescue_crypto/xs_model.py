"""Every bad rule as an input to one cross-sectional model, refitted each January on earlier years only."""
from common import *
import book as BK
B = BK.Book(seal=None)
days = B.P["close"].index; cols = B.P["close"].columns; ND, NC = len(days), len(cols)
z = np.load(DATA / "feat.npz"); di, ci = z["di"], z["ci"]; nb, nr = list(z["nb"]), list(z["nr"])
Xb, Xr = z["Xb"], z["Xr"]
rk = rank_daily().reindex(columns=cols).to_numpy()[di, ci]
yr = days.year.to_numpy()
order = pd.Series(np.arange(len(di))).groupby(di).indices


def xsrank(X, m):
    """centred percentile rank inside each day over the universe m; missing = 0"""
    d = pd.DataFrame(X[m]).groupby(di[m]).rank(pct=True).to_numpy(np.float32) - .5
    out = np.zeros(X.shape, np.float32); d -= pd.DataFrame(d).groupby(di[m]).transform("mean").to_numpy(np.float32)
    out[m] = np.nan_to_num(d); return out


net = B.net.to_numpy(); valid = B.P["open"].notna().to_numpy()


def target(h):
    """sum of daily net returns from tomorrow's open over h days"""
    cs = np.vstack([np.zeros((1, NC)), np.cumsum(np.nan_to_num(net), 0)])
    e = np.minimum(np.arange(ND) + 1 + h, ND); y = cs[e] - cs[np.minimum(np.arange(ND) + 1, ND)]
    y[np.arange(ND) + 1 + h > ND - 1] = np.nan
    return y


def fit(X, y, lam):
    A = X.T @ X; return np.linalg.solve(A + lam * np.trace(A) / len(A) * np.eye(len(A)), X.T @ y)


def walk(X, m, h, lam, first=2021):
    y = target(h)[di, ci]; ok = m & np.isfinite(y)
    yr_ = pd.Series(y[ok]).groupby(di[ok]).rank(pct=True).to_numpy() - .5
    Y = np.zeros(len(di), np.float32); Y[ok] = yr_
    s = np.full(len(di), np.nan)
    for t in range(first, 2027):
        cut = np.searchsorted(yr, t) - h - 1
        tr, te = ok & (di < cut), m & (yr[di] == t)
        s[te] = X[te] @ fit(X[tr], Y[tr], lam)
    S = np.full((ND, NC), np.nan); S[di, ci] = s
    return pd.DataFrame(S, days, cols)


def weights(S, H, q=.2):
    r = S.rank(axis=1, pct=True); v = 1 / B.F["vol30"].clip(lower=.01)
    L, K = v.where(r > 1 - q), v.where(r <= q)
    L, K = L.div(L.sum(axis=1), axis=0).fillna(0), K.div(K.sum(axis=1), axis=0).fillna(0)
    ok = (S.notna().sum(axis=1) >= 15).astype(float)
    return (.5 * L - .5 * K).mul(ok, axis=0).rolling(H, min_periods=1).mean().shift(1).fillna(0)


def row(W, a="2021", **k):
    x, x2 = B.pnl(W)[a:], B.pnl(W, 2)[a:]; g = B.pnl(W, 0)[a:]; s = BK.stat(x)
    eq = (1 + x).prod() ** (365 / len(x)) - 1
    return dict(**k, sr0=BK.stat(g)["sr"], sr=s["sr"], sr2=BK.stat(x2)["sr"], cagr=eq * 100, dd=s["dd"], turn=W.diff().abs().sum(axis=1)[a:].mean() * 100,
                yrs=" ".join(f"{v:+.0f}" for v in x.groupby(x.index.year).sum() * 100))


if __name__ == "__main__":
    rows = []
    FL = {"taker7": 1, "fund3": -1}
    for lo, hi in ((1, 40), (1, 80), (41, 150)):
        m = (rk >= lo) & (rk <= hi)
        RB, RR = xsrank(Xb, m), xsrank(Xr, m)
        nf = [i for i, n in enumerate(nb) if not n.startswith(("taker", "fund"))]
        flow = np.full((ND, NC), np.nan); flow[di[m], ci[m]] = (RB[:, nb.index("taker7")] - RB[:, nb.index("fund3")])[m]
        Fw = pd.DataFrame(flow, days, cols)
        for H in (7, 14):
            WF = weights(Fw, H); rows.append(row(WF, set="flow", u=f"{lo}-{hi}", H=H, lam=0))
            for nmx, X in (("rules", RR), ("price", RB[:, nf]), ("rules+price", np.hstack([RR, RB[:, nf]])), ("all", np.hstack([RR, RB]))):
                for lam in (1., 10.):
                    W = weights(walk(X, m, H, lam), H); r = row(W, set=nmx, u=f"{lo}-{hi}", H=H, lam=lam)
                    r["cF"] = B.pnl(W)["2021":].corr(B.pnl(WF)["2021":]); rows.append(r)
    t = pd.DataFrame(rows); t.to_csv(HERE / "xs_model.csv", index=False)
    pd.set_option("display.width", 220); print(t.round(2).to_string(index=False))
