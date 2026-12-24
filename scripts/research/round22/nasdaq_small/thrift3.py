"""Are converted savings banks better than any other small bank? Same cap band, equal weight, sessions 252 to 756 after the first price"""
from book22 import *
o = pd.read_parquet(W / "thrift.parquet"); c = duckdb.connect(); b = c.execute(f"select distinct cik, any_value(sic) sic from '{F19}/idx.parquet' where sic in ('6035','6036','6022','6021') group by 1").df(); b["j"] = b.cik.map(JX); J = b.dropna().j.astype(int).values; mc = np.array(MC[:, J]); P_ = np.array(P[:, J]); conv = set(o.j)
a6 = int(np.searchsorted(yr, 2016)); RR = np.stack([rcol(j) for j in J], 1); alive = np.arange(T)[:, None] <= LAST[J]; m = pd.DataFrame(mc).ffill(limit=10).shift(1).values; ok = alive & (m >= 3e7) & (m < 3e8) & ~np.isin(J, list(conv)); r = np.where(ok, RR, 0).sum(1) / np.maximum(ok.sum(1), 1); line("all other banks, cap $30-300m", r); print("names", ok[yr >= 2016].sum(1).mean().round(0), "corr IWM", np.corrcoef(r[a6:], IWM[a6:])[0, 1].round(2))
def basket(a, z, cap=3e8):
    num, den, cost = np.zeros(T), np.zeros(T), np.zeros(T)
    for q in o.itertuples():
        s = q.k + a; x = min(q.k + z, LAST[q.j] + 1, T)
        if s >= x: continue
        num[s:x] += rcol(q.j)[s:x]; den[s:x] += 1; cost[s] += spread(np.array([q.j]), np.array([s]), np.array([1e8]))[0] + .0005; cost[x - 1] += spread(np.array([q.j]), np.array([x - 1]), np.array([1e8]))[0] + .0005
    w = 1 / np.maximum(den, 10); return num * w - cost * w + (1 - den * w) * TB, den
x, den = basket(252, 756); line("converted banks 252-756, after costs, 10%+ each", x); h = x - r; print("minus other small banks: %.1f a year, t %.1f" % (25200 * h[a6:].mean(), h[a6:].mean() / h[a6:].std() * (T - a6) ** .5)); y = x[a6:]; A = np.c_[np.ones(T - a6), r[a6:], IWM[a6:]]; bb, *_ = np.linalg.lstsq(A, y, rcond=None); u = y - A @ bb; print("extra over banks and IWM %.1f%% t %.1f betas %s" % (25200 * bb[0], bb[0] / np.sqrt(np.linalg.inv(A.T @ A)[0, 0] * u.var()), bb[1:].round(2)))
