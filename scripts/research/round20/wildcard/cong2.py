"""Calendar-time books that copy Congress from the filing day: equal weight in every open copy, held h sessions, 0.05% a side. Alpha against SPY and QQQ-like growth (own size group), rolling choice."""
from cong1 import *; import itertools
e = load(); e = e[~e.opt].copy(); e = e.sort_values("k").reset_index(drop=True)
# track record of each member: mean size-group excess over 63 sessions of buys (minus sales) that were finished before this filing
e["sg"] = np.where(e.buy, e.g63, -e.g63); past = np.full(len(e), np.nan)
for m, g in e.groupby("bioguide_id"):
    k, v = g.k.values, np.clip(g.sg.values, -1, 1); 
    for a, i in enumerate(g.index): q = (k < k[a] - 64) & np.isfinite(v); past[i] = v[q].mean() * np.sqrt(q.sum()) / (v[q].std() + .05) if q.sum() >= 15 else np.nan
e["past"] = past; b = e[e.buy].copy(); w = b.groupby("j")["k"].transform(lambda s: [((s.values <= x) & (s.values > x - 63)).sum() for x in s.values]); b["nb"] = w; s_ = e[~e.buy]
SPY, IWM = B["SPY"], B["IWM"]; js = np.unique(b.j); RR = {j: np.nan_to_num(np.array(R[:, j], "f4")) for j in js}
def book(g, h):
    num = np.zeros(T); den = np.zeros(T); lastk = {}
    for j, k in zip(g.j.values, g.ent.values):
        a = max(k, lastk.get(j, 0)); z = min(k + h, LAST[j] + 1, T)
        if z > a + 0: num[a + 1:z] += RR[j][a + 1:z]; den[a + 1:z] += 1; lastk[j] = z    # entered at the open or close of k, earns from the next session (open-to-close of k left out)
    r = np.where(den >= 5, num / np.maximum(den, 1), 0); return r - np.where(den >= 5, 2 * .0005 / h, 0), den
def stat(r, a, z=T):
    x, y = r[a:z], SPY[a:z]; g = np.flatnonzero(x != 0); g0 = g[0] if len(g) else 0; x, y, i = x[g0:], y[g0:], IWM[a:z][g0:]; X = np.c_[np.ones(len(x)), y, i - y]; bt, *_ = np.linalg.lstsq(X, x, rcond=None); rs = x - X @ bt; se = np.sqrt(np.linalg.inv(X.T @ X)[0, 0] * rs.var()); return dict(cagr=100 * ((1 + x).prod() ** (252 / len(x)) - 1), spy=100 * ((1 + y).prod() ** (252 / len(y)) - 1), alpha=100 * 252 * bt[0], t=bt[0] / se, beta=bt[1])
F1 = dict(all=lambda x: x.amt > 0, big=lambda x: x.amt >= 50001, mid=lambda x: x.amt >= 15001, fast=lambda x: x.lag <= 10, fastbig=lambda x: (x.lag <= 30) & (x.amt >= 50001), many=lambda x: x.nb >= 4, skilled=lambda x: x.past > 1, unskilled=lambda x: x.past < -1, senate=lambda x: x.chamber == "senate", mega=lambda x: x.mc >= 1e11, small=lambda x: x.mc < 1e10, skilledbig=lambda x: (x.past > 1) & (x.amt >= 15001))
res = {}; a0 = int(np.searchsorted(days, np.datetime64("2014-06-01")))
for (n, f), h in itertools.product(F1.items(), (21, 63, 126, 252)):
    r, d = book(b[f(b)], h); q = stat(r, a0); res[(n, h)] = r; print(f"{n:11s} hold {h:3d} names {d[a0:].mean():6.0f} " + " ".join(f"{k} {v:6.2f}" for k, v in q.items()))
K = list(res); M = np.array([res[k] for k in K]); out = np.zeros(T)
for y in range(2017, 2027):
    t = (yr < y) & (np.arange(T) >= a0); ex = M[:, t] - SPY[t]; q = np.argsort(-(ex.mean(1) / (ex.std(1) + 1e-9)))[:3]; out[yr == y] = M[q][:, yr == y].mean(0); print(y, [K[i] for i in q], "book", round(100 * ((1 + out[yr == y]).prod() - 1), 1), "SPY", round(100 * ((1 + SPY[yr == y]).prod() - 1), 1))
a1 = int(np.argmax(yr == 2017)); print("ROLLING top 3 by past edge over SPY", {k: round(v, 2) for k, v in stat(out, a1).items()}); x = out - SPY; print("excess Sharpe", round(x[a1:].mean() / x[a1:].std() * 252 ** .5, 2))
