"""Stress and luck for final.py; the yearly choice stays the one made at normal costs"""
from final import *
e, r = tables(); z = np.load(W / "final_grid.npz"); G, I_ = z["G"].astype("f8"), z["I"].astype("f8"); x, i, c = roll(G, I_); only = set(np.concatenate(list(c.values()))); print("versions used", len(only))
fdc = {n: (lambda f: np.nan_to_num(pd.Series(f.ret.values, pd.to_datetime(f.iloc[:, 0]).values.astype("datetime64[D]")).reindex(days).values))(pd.read_csv(RS / f"round21/review_filing_drift_2/returns_{n}_corrected.csv")) for n in ("fast", "fast_hedged")}
def go(nm, e_, r_, **k): g, iv, _ = grid(e_, r_, only, **k); y, w, _ = roll(g, iv, ch=c); line(nm, y, w); s = st(hedged(y, w)); print("     hedged %.1f%% sharpe %.2f dd %.0f" % (s["cagr"], s["sh"], s["dd"]), flush=True); return y, w
part = sys.argv[1] if len(sys.argv) > 1 else ""
if part == "a":
    line("base", x, i); go("open pays 2 half-spreads", e, r, oc=2.); go("everything at the first close", e.assign(io=False), r.assign(io=False))
    go("one session late at the close", e.assign(io=False, ent=e.ent + 1), r.assign(io=False, ent=r.ent + 1)); go("$5 and more", e[e.p >= 5], r[r.p >= 5]); go("traded $250k+ a day", e[e.dv20 >= 2.5e5], r[r.dv20 >= 2.5e5]); go("traded $1m+ a day", e[e.dv20 >= 1e6], r[r.dv20 >= 1e6])
if part == "b":
    go("raises only", e[:0], r); go("jumps only", e, r[:0]); go("names with a Yahoo series", e[SRC[e.j] == 1], r[SRC[r.j] == 1]); b = max(range(2016, 2027), key=lambda y: np.prod(1 + x[yr == y])); m = yr != b
    for n, s in (("plain", x), ("hedged", hedged(x, i))): b = max(range(2016, 2027), key=lambda y: np.prod(1 + s[yr == y])); q = s[(yr >= 2016) & (yr != b)]; print(n, "without", b, "%.1f%%" % (100 * (np.prod(1 + q) ** (252 / len(q)) - 1)))
    d = pd.DatetimeIndex(days[a6:])
    for n, s in (("plain", x), ("hedged", hedged(x, i))): v = pd.Series(s[a6:], d); g = lambda f: ((1 + v).groupby(f).prod() - 1); w_, mo = g(d.to_period("W")), g(d.to_period("M")); print(n, "green days %.0f weeks %.0f months %.0f, worst day %.1f week %.1f month %.1f" % (100 * (v > 0).mean(), 100 * (w_ > 0).mean(), 100 * (mo > 0).mean(), 100 * v.min(), 100 * w_.min(), 100 * mo.min()))
    H_ = hedged(x, i); print("corr with Filing Drift fast %.2f, hedged both %.2f" % (np.corrcoef(x[a6:], fdc["fast"][a6:])[0, 1], np.corrcoef(H_[a6:], fdc["fast_hedged"][a6:])[0, 1])); line("half and half with Filing Drift, hedged", .5 * H_ + .5 * fdc["fast_hedged"]); line("  plain", .5 * x + .5 * fdc["fast"]); line("Filing Drift fast hedged", fdc["fast_hedged"])
    A = np.c_[np.ones(T - a6), IWM[a6:], SPY[a6:], fdc["fast"][a6:]]; y = x[a6:]; b_, *_ = np.linalg.lstsq(A, y, rcond=None); u = y - A @ b_; se = np.sqrt(np.diag(np.linalg.inv(A.T @ A)) * u.var()); print("extra return a year over IWM, SPY and Filing Drift: %.1f%% (t %.1f), betas %s" % (252 * 100 * b_[0], b_[0] / se[0], b_[1:].round(2)))
if part == "c":
    v = (1.5e8, .05, .7, 21, 20, 1e9); v2 = (3e8, .05, .7, 42, 20, 1e9); k8 = pd.read_parquet(W / "k8_tab.parquet"); p = k8[(k8["i2.02"] == 1) & (k8.p0 >= 2) & (k8.mc >= 4e7) & (k8.mc < 1e9) & (k8.y >= 2015)].copy(); p["hs"] = spread(p.j.values, p.ent.values, p.mc.values); p = p[p.hs < .015]; p["p"] = p.p0; p["sc"] = .5; R_ = np.random.default_rng(5)
    for v in (v, v2):
        u = events(e, r, v); y, w, t = book(u, v[3], v[4], d0=d1); line(f"ours {v}", y, w); t = t[t.t0 >= a6]; print("   trades", len(t), "stocks", t.j.nunique(), "buying days", t.t0.nunique(), "win %.2f mean %.3f median %.3f average win %.3f average loss %.3f" % ((t.ret > 0).mean(), t.ret.mean(), t.ret.median(), t.ret[t.ret > 0].mean(), t.ret[t.ret <= 0].mean()))
        s = t.sort_values("ret", ascending=False); print("   sum of trades %.1f, without the best 10 %.1f, best 20 %.1f" % (t.ret.sum(), s.ret[10:].sum(), s.ret[20:].sum())); print("   best:", " ".join(f"{YS[a] or ciks[a]}:{str(days[b])}:{c_:+.1f}" for a, b, c_ in zip(s.j[:12], s.t0[:12], s.ret[:12])))
        for nm, pool in (("random earnings releases, same months and size", p), ("random jumps of the same size of move, any rank", p[p.day0 > .05])):
            o = []; cut = 1.5e8 if v[0] == 1.5e8 else 3e8; mon = {q: pool.index[(ym[pool.k] == q) & (pool.mc < cut)].values for q in np.unique(ym[u.k])}; mon2 = {q: pool.index[(ym[pool.k] == q) & (pool.mc >= cut)].values for q in mon}; n1 = u[u.mc < cut].groupby(ym[u.k[u.mc < cut]]).size(); n2 = u[u.mc >= cut].groupby(ym[u.k[u.mc >= cut]]).size()
            for _ in range(60):
                ix = [R_.choice(mon[q], min(n, len(mon[q])), replace=False) for q, n in n1.items()] + ([R_.choice(mon2[q], min(n, len(mon2[q])), replace=False) for q, n in n2.items()] if nm.startswith("random earn") else [R_.choice(mon2[q], min(n, len(mon2[q])), replace=False) for q, n in n2.items()])
                w_ = p.loc[np.concatenate(ix), C].copy(); w_["sc"] = R_.random(len(w_)); y_, i_, _ = book(w_, v[3], v[4], d0=d1); o.append((st(y_)["cagr"], st(y_)["sh"], st(hedged(y_, i_))["cagr"]))
            o = np.array(o); print(f"   60 x {nm}: mean {o[:,0].mean():.1f}% best {o[:,0].max():.1f}%, best Sharpe {o[:,1].max():.2f}; hedged mean {o[:,2].mean():.1f}% best {o[:,2].max():.1f}%", flush=True)
if part == "d":
    g, iv, TR = grid(e, r, only); t = pd.concat([TR[v].assign(v=v)[lambda d: (yr[d.t0] == y)] for y, vs in c.items() for v in vs]); print("chain trades (five sleeves)", len(t), "different purchases", len(t.drop_duplicates(["j", "t0"])), "stocks", t.j.nunique(), "buying days", t.t0.nunique(), "win %.3f mean %.4f median %.4f avg win %.3f avg loss %.3f worst %.2f" % ((t.ret > 0).mean(), t.ret.mean(), t.ret.median(), t.ret[t.ret > 0].mean(), t.ret[t.ret <= 0].mean(), t.ret.min()))
    q = t.drop_duplicates(["j", "t0", "t1"]).copy(); xi = np.array([np.prod(1 + IWM[a:b + 1]) - 1 for a, b in zip(q.t0, q.t1)]); m_, tt, n_ = cm(q.ret.values - xi, q.t0.values); print("a trade minus IWM %.2f%% (t by month %.1f), beats IWM %.2f" % (100 * m_, tt, (q.ret.values > xi).mean()))
    R_ = np.random.default_rng(7); o = []
    for _ in range(15): ke, kr = R_.random(len(e)) < .85, R_.random(len(r)) < .85; g, iv, _t = grid(e[ke], r[kr], only); y, w, _c = roll(g, iv, ch=c); o.append((st(y)["cagr"], st(hedged(y, w))["cagr"], st(hedged(y, w))["sh"]))
    o = np.array(o); print("15 runs that miss 15%% of the signals at random: plain %.1f to %.1f (mean %.1f), hedged %.1f to %.1f (mean %.1f), hedged Sharpe %.2f to %.2f" % (o[:, 0].min(), o[:, 0].max(), o[:, 0].mean(), o[:, 1].min(), o[:, 1].max(), o[:, 1].mean(), o[:, 2].min(), o[:, 2].max()), flush=True)
if part == "e":
    zz = np.load(W / "jr.npz"); k8 = pd.read_parquet(W / "k8_tab.parquet")
    for s in [q for q in zz.files if q not in ("jr1.0", "jr0.3", "jr3.0", "ten")]:
        e2 = k8.copy(); e2["sc"] = zz[s]; e2 = e2[np.isfinite(e2.sc) & (e2.p0 >= 2) & (e2.day0 > .03)]; e2["hs"] = spread(e2.j.values, e2.ent.values, e2.mc.values); e2 = e2[e2.hs < .015]; e2["p"] = e2.p0; go(f"ranking {s}", e2, r)
    e2 = k8.copy(); e2["sc"] = 1.; e2 = e2[(e2["i2.02"] == 1) & (e2.p0 >= 2) & (e2.day0 > .03) & (e2.mc < 3e8)]; e2["hs"] = spread(e2.j.values, e2.ent.values, e2.mc.values); e2 = e2[e2.hs < .015]; e2["p"] = e2.p0; go("no ranking at all", e2, r)
