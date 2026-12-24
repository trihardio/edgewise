import numpy as np, pandas as pd, cal, book, clock, warnings; warnings.filterwarnings("ignore")
from book import I, r, ro, bill, net, st, sh, CT
rng = np.random.default_rng(7); G = clock.GRID; W = np.column_stack([w.TLT.values for w in G.values()]); Y = I.year.values; cost = np.abs(np.diff(W, axis=0, prepend=0)) * .0005 + np.clip(-W, 0, None) * .005 / 252
def quick(R, pick):
    P = W * R[:, None] - cost; out = []
    for y in range(2008, 2027): h = P[Y < y]; s = h.mean(0) / h.std(0); b = np.argsort(-s)[:pick]; out.append((W[Y == y][:, b].mean(1) * R[Y == y]) - cost[Y == y][:, b].mean(1))   # idle money left out of both
    x = np.concatenate(out); return x.mean() / x.std() * 252 ** .5, x.mean() * 252 * 100
R = r.TLT.fillna(0).values
for p in (1, 20, 216):
    real = quick(R, p); d = np.array([quick(np.roll(R, k), p) for k in rng.integers(30, len(R) - 30, 300)]); print(f"clock best {p}: excess sharpe {real[0]:.2f} ({real[1]:.1f}% a year over cash); calendars shifted at random: mean {d[:,0].mean():.2f}, 95th {np.quantile(d[:,0], .95):.2f}, best of 300 {d[:,0].max():.2f}; share above real {(d[:,0] >= real[0]).mean():.3f}")
print("\nTMF, the 3x fund, at a third of the size: same exposure, a third of the trading cost")
rt = r.TMF; 
for p in (1, 20, 216):
    w = pd.read_parquet(cal.D / f"clock{p}.parquet").reindex(I).fillna(0)["TLT"]; t = (w / 3).to_frame("TMF"); print(p, "TLT", st(net(w.to_frame("TLT"), r)["2010":], 0)); print("   TMF/3", st(net(t, r)["2010":])); print("   TMF/3 2x cost", st(net(t, r, 2)["2010":], 0), "| TMF at 2/3 (2x exposure)", st(net(t * 2, r)["2010":], 0))
print("\nquarter starts: 29 funds, all equally, first 15 sessions, against random 15-session windows")
Q = r[[c for c in CT]].copy(); B_ = Q.mean(axis=1); m = cal.start(I, "Q", 1, 15); e = m.astype(int).diff().abs().fillna(0) * .0005; b0 = bill
real = (B_.where(m, 0) - e - b0.where(m, 0))["2008":]; d = []
for i in range(500):
    s = int(rng.integers(20, len(I) - 20)); mm = pd.Series(np.roll(m.values, s), I); d.append(sh((B_.where(mm, 0) - e - b0.where(mm, 0))["2008":]))
print(f"excess sharpe {sh(real):.2f}, shifted mean {np.mean(d):.2f}, 95th {np.quantile(d, .95):.2f}, share above {np.mean(np.array(d) >= sh(real)):.3f}; 2003-12 {sh((B_.where(m,0)-e-b0.where(m,0))[:'2012']):.2f} 2013-19 {sh(real['2013':'2019']):.2f} 2020-26 {sh(real['2020':]):.2f}")
s9 = cal.start(book.r.index, "Q", 1, 15)
print("\none account: clock (all versions) and quarter funds (rolling 10), never above 1x")
cl = pd.read_parquet(cal.D / "clock216.parquet").reindex(I).fillna(0); c20 = pd.read_parquet(cal.D / "clock20.parquet").reindex(I).fillna(0); q = pd.read_parquet(cal.D / "qw10.parquet").reindex(I).fillna(0)
for n, a in (("all", cl), ("best 20", c20)):
    t = pd.concat([a, q], axis=1); g = t.abs().sum(axis=1).clip(lower=1); u = t.div(g, axis=0); x = net(u, r)["2010":]; print(n, st(x)); print("   2x cost", st(net(u, r, 2)["2010":], 0), "| open", st(net(u, ro)["2010":], 0), "\n   correlation of parts", round(net(a, r)["2010":].corr(net(q, r)["2010":]), 2), "gross", round(u.abs().sum(axis=1)["2010":].mean(), 2)); x.rename("ret").rename_axis("date").to_csv(cal.D / f"combo_{n.replace(' ', '')}.csv")
