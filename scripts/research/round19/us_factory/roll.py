"""Rolling proof: each January the five versions with the best Sharpe on all earlier years trade the next year, a fifth of the money each."""
from sim import *
g = np.load(D / "grid.npz"); S, X = g["S"], g["X"]; d = pd.DatetimeIndex(g["days"]); inf = pd.read_csv(D / "grid_info.csv"); IW = pd.Series(etf("IWM"), pd.DatetimeIndex(days)).reindex(d).values; SP = pd.Series(etf("SPY"), pd.DatetimeIndex(days)).reindex(d).values
Xp = np.vstack([np.zeros((1, X.shape[1])), X[:-1]]); H = S - Xp * IW[:, None] - .00002 * Xp; C = S + (1 - np.minimum(Xp, 1)) * SP[:, None] - np.abs(np.diff(Xp, axis=0, prepend=0)) * .0005
def chain(M, y0=2014, show=False, key="sh"):
    out = []; ys = d.year.values
    for Y in range(y0, 2027):
        p = M[ys < Y]; sc = p.mean(0) / (p.std(0) + 1e-9) if key == "sh" else np.log1p(p).mean(0); q = np.argsort(-sc)[:5]; out.append(pd.Series(M[ys == Y][:, q].mean(1), d[ys == Y]))
        if show: print(Y, inf.iloc[q].drop(columns=["n", "tr"]).values.tolist())
    return pd.concat(out)
if __name__ == "__main__":
    m = d.year >= 2014; print("IWM", stats(pd.Series(IW[m], d[m])), "SPY", stats(pd.Series(SP[m], d[m])))
    for nm, M in (("long, idle cash", S), ("hedged IWM", H), ("idle in SPY", C)):
        for key in ("sh", "cagr"): s = chain(M, key=key); print(nm, key, stats(s), by_year(s))
        A = M[m]; q = np.array([stats(pd.Series(A[:, i], d[m]))["sh"] for i in range(A.shape[1])]); print("   all versions Sharpe 10/50/90 pct", np.percentile(q, [10, 50, 90]).round(2), "share positive", (A.mean(0) > 0).mean().round(2))
    chain(S, show=True)
