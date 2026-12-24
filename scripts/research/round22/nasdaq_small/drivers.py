"""What separates the jumps that go on? Rank correlation of each fact with the next 21/42 sessions, earnings jumps over 5% at $40-300m, two eras; to 2020 only for choosing"""
from book22 import *
e = pd.read_parquet(W / "k8_tab.parquet"); z = np.load(W / "k8_x.npz"); X, nm = z["X"], z["names"]; m = ((e["i2.02"] == 1) & (e.day0 > .05) & (e.mc < 3e8) & (e.p0 >= 2)).values; k = e.k.values[m]; o = []
from scipy.stats import rankdata
def ic(x, y):
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 300 or np.unique(x[ok]).size < 2: return np.nan, np.nan
    a, b = rankdata(x[ok]), rankdata(y[ok]); r = np.corrcoef(a, b)[0, 1]; return r, r * ok.sum() ** .5
Y = (e.x21.clip(-1, 1).values + e.x42.clip(-1, 1).values)[m]; early = e.y.values[m] <= 2020
for q, n in enumerate(nm): a = ic(X[m, q][early], Y[early]); b = ic(X[m, q][~early], Y[~early]); o.append((n, a[0], a[1], b[0], b[1]))
o = pd.DataFrame(o, columns=["fact", "ic_to20", "t", "ic_21on", "t2"]).dropna().round(3); o["s"] = np.sign(o.t) * np.minimum(np.abs(o.t), 99); o = o.reindex(o.t.abs().sort_values(ascending=False).index); print(m.sum(), "same sign later", (np.sign(o.t.head(40)) == np.sign(o.t2.head(40))).mean()); print(o.drop(columns="s").head(34).to_string(index=False))
