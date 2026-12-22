"""Same picks, fund-market risk sold off: each fund's NAV betas (3-day returns, past 250 days, refreshed quarterly) on SPY, TLT, HYG (LQD before 2008).
Hedge cost: 0.05% a side on hedge turnover plus 0.5% a year borrow; short proceeds earn nothing."""
from cef_book import *
E = pd.DataFrame({k: yh.get(k, "us").adj for k in ("SPY", "TLT", "HYG", "LQD", "IWM", "MUB")}).reindex(C.index).ffill(limit=3); er = E.pct_change(fill_method=None); er["HYG"] = er.HYG.where(er.index >= "2008-06-01", er.LQD); H3 = er[["SPY", "TLT", "HYG"]].fillna(0)
def betas():
    f = yh.H / "cef_beta.pkl"
    if f.exists(): return pd.read_pickle(f)
    nr = na.pct_change(fill_method=None).clip(-.2, .2); B = np.full((len(idx), m, 3), 0., "float32"); q_ = idx.to_period("Q")
    for p in q_.unique():
        b = np.where(q_ == p)[0]; a = b[0]
        if a < 260: continue
        x = H3.iloc[a - 250:a].rolling(3).sum().iloc[2:].to_numpy(); y = nr.iloc[a - 250:a].fillna(0).rolling(3).sum().iloc[2:].to_numpy(); B[b] = np.linalg.solve(x.T @ x + 1e-4 * np.eye(3), x.T @ y).T.clip(-1.5, 1.8)
    pd.to_pickle(B, f); return B
def hedged(args, h=1.):
    x, tn, W = book(*args, ids=True); B = betas(); w = np.zeros((len(idx), m)); 
    for d, v in W: w[idx.get_loc(d)] = v
    e = np.einsum("tj,tjk->tk", w, B); e = np.vstack([np.zeros((1, 3)), e[:-1]]); cost = np.abs(np.diff(e, axis=0, prepend=0)).sum(1) * .0005 + np.abs(e).sum(1) * .005 / 252; hr = pd.Series((e * H3.to_numpy()).sum(1) + cost, idx).reindex(x.index); return x, x - h * hr, tn / (len(x) / 252)
if __name__ == "__main__":
    for a in (("C5", 5, .005, "C"), ("C5", 10, .005, "C"), ("C5", 20, .005, "C"), ("C10", 10, .005, "C"), ("O10", 10, .005, "O")):
        x, y, tn = hedged(a); print(a, "turn %.0fx a year" % tn); print("  long  sr %.2f cagr %.1f dd %.1f" % stat(x["2006":]), yrs(x["2006":])); print("  hedged sr %.2f cagr %.1f dd %.1f" % stat(y["2006":]), "vol %.1f" % (y.std() * 1587), yrs(y["2006":]), "corr SPY %.2f" % y.corr(SPY))
    M = pd.concat([H3, AVG.rename("avg")], axis=1).reindex(x.index); x = book("C5", 10, .005, "C")[0]; Z = np.c_[np.ones(len(x)), M.fillna(0).to_numpy()]; b = np.linalg.lstsq(Z, x.to_numpy(), rcond=None)[0]; e = x - Z @ b; print("alpha over SPY, TLT, HYG and the average fund: %.1f%% a year, t %.1f, betas %s" % (b[0] * 25200, b[0] / (e.std() / len(x) ** .5), b[1:].round(2)))
