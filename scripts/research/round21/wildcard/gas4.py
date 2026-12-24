"""Petrol: is 'the quote leans too far with yesterday's move' real? Plain rule, hours, fills one hour later, shuffled moves, weekdays."""
from gaslib import *
import logit
m = markets(); a = series(m)["2026-03-20":]; fee = lambda P: .07 * P * (1 - P)
q = pd.read_csv(D / "data/pk/KXAAAGASD.tsv", sep="\t", names=QC).merge(m[["t", "d", "f", "r"]], on="t"); q["yes"] = (q.r == "yes") * 1.; q["k"] = ((q.d.astype("datetime64[s]").astype("int64") + 5 * 3600 - q.ts) / 3600).round().astype(int)  # hours to the close
q = q.sort_values(["t", "ts"]); g = q.groupby("t"); q["bid1"] = g.bid.shift(-1); q["ask1"] = g.ask.shift(-1); q["vol1"] = g.vol.shift(-1); q["mid"] = (q.bid + q.ask) / 2
dd = a.diff() * 100; q["d1"] = dd.shift(1).reindex(q.d).to_numpy(); q["y"] = dd.reindex(q.d).to_numpy(); q["x0"] = q.f * 100 - a.shift(1).reindex(q.d).to_numpy() * 100
lg = lambda x: np.log(x.clip(.01, .99) / (1 - x.clip(.01, .99)))
# what the quotes say about tomorrow's change: mean of the ladder
def implied(z):
    z = z.sort_values("x0"); p = np.minimum.accumulate(z.mid.to_numpy()); x = z.x0.to_numpy(); 
    if len(x) < 4 or p[0] < .8 or p[-1] > .2: return np.nan
    w = -np.diff(p); return (w * (x[1:] + x[:-1]) / 2).sum() / w.sum()
for k in (12, 9, 7, 5, 3, 1):
    z = q[(q.k == k) & (q.ask - q.bid < .3)]; i = z.groupby("d").apply(implied, include_groups=False).dropna(); y = dd.reindex(i.index); d1 = dd.shift(1).reindex(i.index); e = y - i; ok = d1.notna() & e.notna(); e, d1, i2 = e[ok], d1[ok], i[ok]
    X = np.c_[np.ones(len(e)), d1, i2]; b, *_ = np.linalg.lstsq(X, e, rcond=None); s = np.sqrt(((e - X @ b) ** 2).sum() / (len(e) - 3) * np.diag(np.linalg.inv(X.T @ X)))
    print(f"{k:2d} h to close: {len(e)} days, miss of the quotes rmse {e.std():.2f}c mean {e.mean():+.2f}; corr with last move {e.corr(d1):+.2f}, with implied move {e.corr(i2):+.2f}; regression t: last move {b[1] / s[1]:+.1f}, implied {b[2] / s[2]:+.1f}; by half corr {e.iloc[:len(e)//2].corr(d1):+.2f} {e.iloc[len(e)//2:].corr(d1):+.2f}; miss by weekday {e.groupby(e.index.dayofweek).mean().round(2).tolist()}")
def book(z, P, ed, nxt=False, slip=0.):
    b, k = (z.bid1, z.ask1) if nxt else (z.bid, z.ask); k = k + slip; b = b - slip; ys = (z.ask < 1) & (P - z.ask - fee(z.ask) > ed) & (k < 1) & k.notna(); no = (z.bid > 0) & (z.bid - P - fee(z.bid) > ed) & (b > 0) & b.notna()
    return pd.concat([pd.DataFrame({"d": z.d[ys], "t": z.t[ys], "side": "yes", "c": k[ys] + fee(k[ys]), "pay": z.yes[ys], "vol": z.vol1[ys]}), pd.DataFrame({"d": z.d[no], "t": z.t[no], "side": "no", "c": 1 - b[no] + fee(b[no]), "pay": 1 - z.yes[no], "vol": z.vol1[no]})])
def show(n, t):
    pl = t.pay - t.c; g = pl.groupby(t.d).sum(); print(f"{n:44s} bets {len(t):4d} days {len(g):3d} {100 * pl.mean():+5.1f}c a bet {100 * pl.sum() / t.c.sum():+5.1f}% t {g.mean() / g.std() * len(g) ** .5:+.1f} by month {pl.groupby(t.d.dt.month).sum().round(1).tolist()} yes/no {100 * pl[t.side == 'yes'].mean():+.1f}/{100 * pl[t.side == 'no'].mean():+.1f}")
def walk2(z, cols, start=45, step=5, lam=1.):
    days = np.sort(z.d.unique()); P = pd.Series(np.nan, z.index)
    for i in range(start, len(days), step):
        tr = z[z.d < days[i]]; te = z[z.d.isin(days[i:i + step])]; P[te.index] = logit.prob(logit.fit(tr[cols], tr.yes, lam), te[cols])
    return P
def prep(k): z = q[(q.k == k) & (q.ask < 1) & (q.bid > 0) & (q.ask - q.bid < .3) & q.d1.notna()].copy(); z["pm"] = lg(z.mid); z["z1"] = z.d1 * z.mid * (1 - z.mid) * 4; return z
for k in (13, 11, 9, 8, 7, 6, 5, 4, 3, 2, 1):
    z = prep(k); P = walk2(z, ["pm", "z1"]); w = z[P.notna()]; p = P.dropna()
    for ed in (.02, .05): show(f"{k} h to close, edge {ed}", book(w, p, ed)); show("      filled an hour later", book(w, p, ed, True))
r = np.random.default_rng(0); z = prep(7); real = book(z[(P := walk2(z, ["pm", "z1"])).notna()], P.dropna(), .02); real = (real.pay - real.c).sum(); sh = []
for _ in range(60):
    u = pd.Series(z.d.unique()); mp = pd.Series(r.permutation(z.groupby("d").d1.first().to_numpy()), z.groupby("d").d1.first().index); zz = z.copy(); zz["z1"] = zz.d.map(mp).astype(float) * zz.mid * (1 - zz.mid) * 4; P = walk2(zz, ["pm", "z1"]); t = book(zz[P.notna()], P.dropna(), .02); sh.append((t.pay - t.c).sum())
print("real profit", round(real, 1), "$ a contract; shuffled last moves: mean", np.mean(sh).round(1), "95%", np.quantile(sh, .95).round(1), "max", np.max(sh).round(1))
z = prep(7); print("volume in the next hour of the contracts near the money", z[z.mid.between(.2, .8)].vol1.describe().round(0).to_dict())
for nm, c in (("market moves up, last move up", 1), ("last move down", -1)):
    w = z[(np.sign(z.d1) == c) & z.mid.between(.1, .9)]; t = pd.DataFrame({"d": w.d, "side": "no", "c": 1 - w.bid + fee(w.bid), "pay": 1 - w.yes}); show(nm + ": buy NO", t); t = pd.DataFrame({"d": w.d, "side": "yes", "c": w.ask + fee(w.ask), "pay": w.yes}); show(nm + ": buy YES", t)
