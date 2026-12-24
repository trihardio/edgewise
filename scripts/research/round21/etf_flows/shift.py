"""Luck check with the search inside it: slide all 768 position paths against the market, choose top 10% each January again, measure the rolling alpha."""
from clock2 import *
c = list(B); Wm = W[c].to_numpy("float32"); T_ = [k[:3] for k in c]; R = np.stack([(bh[t] - rfb).to_numpy("float32") for t in T_], 1); Wd = np.abs(np.diff(Wm, axis=0, prepend=Wm[:1])) * 5e-4; base = Wm * 0 + np.maximum(Wm - 1, 0) * (.005 / 252)
yr = B.index.year.values; mk = np.nan_to_num(((bh["NDX"] + bh["SPX"]) / 2 - rfb).values)
def run(k):
    w = np.roll(Wm, k, 0); e = np.nan_to_num(w * R - np.roll(Wd, k, 0) - np.roll(base, k, 0)); out = np.full(len(e), np.nan)
    cs, c2 = np.cumsum(e, 0), np.cumsum(e ** 2, 0)
    for y in range(2011, 2027):
        i = np.searchsorted(yr, y); n = i; m = cs[i - 1] / n; s = m / np.sqrt(c2[i - 1] / n - m ** 2); q = np.argsort(-np.nan_to_num(s, nan=-9))[:76]; j = yr == y; out[j] = e[j][:, q].mean(1)
    g = ~np.isnan(out); x, m = out[g], mk[g]; b = np.cov(x, m)[0, 1] / m.var(); a = x - b * m; return a.mean() * 25200, a.mean() / a.std() * len(a) ** .5, x.mean() / x.std() * 15.87
o = run(0); rng = np.random.default_rng(5); S_ = np.array([run(int(k)) for k in rng.integers(250, len(Wm) - 250, 300)]); print("real alpha %.1f t %.1f Sharpe %.2f" % o, "| 300 slides beat it: alpha %.3f t %.3f Sharpe %.3f" % tuple((S_ >= np.array(o)).mean(0)), "| slides' alpha 5/50/95", np.percentile(S_[:, 0], [5, 50, 95]).round(1), "Sharpe", np.percentile(S_[:, 2], [5, 50, 95]).round(2))
r = pd.read_pickle(D / "clock_r.pkl"); print("corr with QQQ %.2f, SPY %.2f" % (r.corr(bh["NDX"].reindex(r.index)), r.corr(bh["SPX"].reindex(r.index))))
q = (ex.mean() / ex.std()).nlargest(76).index; ex_ = pd.Series(q).str.split("|", expand=True); print("2027 pick:", {i: ex_[i].value_counts().head(8).to_dict() for i in range(6)}); (D.parent / "picks_2027.txt").write_text("\n".join(q))
