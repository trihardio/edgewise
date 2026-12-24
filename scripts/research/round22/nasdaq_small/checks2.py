"""Luck, stress and figures of the two versions filled at closing prices: checks2.py <next|same> <ranking>; the yearly choice stays the one made at normal costs"""
import sys; from fills import *; from checks import fdc
kind, rank = sys.argv[1], sys.argv[2]; e, r = fill(kind, rank); z = np.load(W / f"fill_{kind}_{rank}.npz"); G, I_ = z["G"].astype("f8"), z["I"].astype("f8"); x, i, c = roll(G, I_); only = set(np.concatenate(list(c.values()))); h = hedged(x, i); d = pd.DatetimeIndex(days[a6:]); FH, FP = fdc["fast_hedged"], fdc["fast"]
print("==", kind, rank, "versions used", len(only), "| first and last day", d[0].date(), d[-1].date(), len(d))
def go(nm, e_, r_, **k): g, iv, _ = grid(e_, r_, only, **k); y, w, _ = roll(g, iv, ch=c); s, q = st(y), st(hedged(y, w)); print(nm.ljust(34).replace("%", "%%") + " plain %.1f%% sh %.2f dd %.0f | hedged %.1f%% sh %.2f dd %.0f" % (s["cagr"], s["sh"], s["dd"], q["cagr"], q["sh"], q["dd"]), flush=True); return s, q
line("plain", x, i); line("hedged", h)
for n, s in (("plain", x), ("hedged", h)):
    b = max(range(2016, 2027), key=lambda y: np.prod(1 + s[yr == y])); q = s[(yr >= 2016) & (yr != b)]; v = pd.Series(s[a6:], d); g = lambda f: ((1 + v).groupby(f).prod() - 1); w_, mo = g(d.to_period("W")), g(d.to_period("M")); print(f"{n}: without {b} {100 * (np.prod(1 + q) ** (252 / len(q)) - 1):.1f}%, green days {100 * (v > 0).mean():.0f} weeks {100 * (w_ > 0).mean():.0f} months {100 * (mo > 0).mean():.0f}, worst day {100 * v.min():.1f} week {100 * w_.min():.1f} month {100 * mo.min():.1f}")
o = IWM[a6:]; k = x[a6:].std() / o.std(); print("IWM at the same swings %.1f%% a year" % (100 * (np.prod(1 + TB[a6:] + k * (o - TB[a6:])) ** (252 / len(o)) - 1)))
A = np.c_[np.ones(T - a6), IWM[a6:], SPY[a6:], FP[a6:]]; b_, *_ = np.linalg.lstsq(A, x[a6:], rcond=None); u = x[a6:] - A @ b_; se = np.sqrt(np.diag(np.linalg.inv(A.T @ A)) * u.var()); print("extra a year over IWM, SPY and Filing Drift %.1f%% (t %.1f)" % (25200 * b_[0], b_[0] / se[0]), "| corr with Filing Drift plain %.2f hedged %.2f" % (np.corrcoef(x[a6:], FP[a6:])[0, 1], np.corrcoef(h[a6:], FH[a6:])[0, 1])); line("half and half with Filing Drift, hedged", .5 * h + .5 * FH); line("Filing Drift alone, hedged", FH)
_, _, TR = grid(e, r, only); q = []
for y in range(2016, 2027):
    for n in c[y]: t = TR[n]; t = t[yr[t.t0] == y].copy(); t["sleeve"] = n; q.append(t)
t = pd.concat(q); u = t.drop_duplicates(["j", "t0"]); print("trades of the five sleeves", len(t), "| different purchases", len(u), "stocks", u.j.nunique(), "buying days", u.t0.nunique(), "| win %.1f%% average %.1f%% median %.1f%% win %.1f%% loss %.1f%% worst %.0f%%" % tuple(100 * np.array([(u.ret > 0).mean(), u.ret.mean(), u.ret.median(), u.ret[u.ret > 0].mean(), u.ret[u.ret <= 0].mean(), u.ret.min()]))); s = u.ret.sort_values(ascending=False); print("sum of trades %.1f, without the best 10 %.1f, best 30 %.1f" % (s.sum(), s[10:].sum(), s[30:].sum())); u.to_csv(W / f"trades_{kind}.csv", index=False)
if len(sys.argv) < 4: go("$5 and more", e[e.p >= 5], r[r.p >= 5]); go("traded $250k+ a day", e[e.dv20 >= 2.5e5], r[r.dv20 >= 2.5e5]); go("traded $1m+ a day", e[e.dv20 >= 1e6], r[r.dv20 >= 1e6]); go("jumps only", e, r[:0]); go("one session later", e.assign(ent=e.ent + 1), r.assign(ent=r.ent + 1)); go("no auction discount: 1.5x costs", e, r, cost=1.5)
if kind == "same" and "stress" in sys.argv or len(sys.argv) < 4 and kind == "same":
    rn = np.random.default_rng(1)
    for sd in (.01, .02): go(f"rise seen at 15:50 with {100*sd:.0f}% noise", e.assign(day0=e.day0 + rn.normal(0, sd, len(e))), r)
    k = np.array([P[a, j] for a, j in zip(e.k, e.j)])
R1, R2 = [], []; rn = np.random.default_rng(7)
for s in range(30): g, iv, _ = grid(e.assign(sc=rn.permutation(e.sc.values)), r[:0], only); y, w, _ = roll(g, iv, ch=c); R1.append(st(y)); R2.append(st(hedged(y, w)))
f = lambda L, k: np.array([a[k] for a in L]); print("30 x the same jumps with shuffled ranks (no raises): plain mean %.1f best %.1f Sharpe best %.2f | hedged mean %.1f best %.1f Sharpe best %.2f" % (f(R1, "cagr").mean(), f(R1, "cagr").max(), f(R1, "sh").max(), f(R2, "cagr").mean(), f(R2, "cagr").max(), f(R2, "sh").max()), flush=True)
k8 = pd.read_parquet(W / "k8_tab.parquet"); p = k8[(k8["i2.02"] == 1) & (k8.p0 >= 2) & (k8.mc < 3e8) & (k8.y >= 2015)].copy(); p["ent"] = p.k if kind == "same" else p.ent; p["io"] = False; p["hs"] = spread(p.j.values, p.ent.values, p.mc.values); p = p[p.hs < .015]; p["p"] = p.p0; R1, R2 = [], []
for s in range(30):
    g, iv = np.zeros((len(GRID), T)), np.zeros((len(GRID), T))
    for n in only:
        v = GRID[n]; m = events(e, r[:0], v); cnt = m.groupby(ym[m.k.values]).size(); w = p[p.mc < v[0]]; mm = ym[w.k.values]; o = rn.random(len(w)); rk = pd.Series(o).groupby(mm).rank().values; w = w[rk <= pd.Series(mm).map(cnt).fillna(0).values].assign(sc=.5, kind="x"); g[n], iv[n], _ = book(w[C].sort_values(["j", "ent"]), v[3], v[4], d0=d1)
    y, w, _ = roll(g, iv, ch=c); R1.append(st(y)); R2.append(st(hedged(y, w)))
print("30 x random earnings releases, same months and number: plain mean %.1f best %.1f Sharpe best %.2f | hedged mean %.1f best %.1f Sharpe best %.2f" % (f(R1, "cagr").mean(), f(R1, "cagr").max(), f(R1, "sh").max(), f(R2, "cagr").mean(), f(R2, "cagr").max(), f(R2, "sh").max()))
