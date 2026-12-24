"""Final numbers of the ECHO BOOK: rolling chain by year on real minutes, controls, attacks. Prints months, days, names. Writes returns_echo_chain.csv (1x, 20 bps a round trip, only sessions of the months that were downloaded)."""
import echo
from echo import *
RT = 20e-4; m0 = got & REP; PY = 168; A_ = v.s30.abs(); v["pr"] = np.array(P)[v.t - 1, v.q]; only = v[A_ > 1.2].copy(); only["both"] = np.where((only.spm.abs() > 1) & (only.spm * only.s30 > 0), only.s30, 0)
US = {"<100m": only.dv < 1e8, "20-100m": only.dv.between(2e7, 1e8), "<200m": only.dv < 2e8, "<100m <10bn": (only.dv < 1e8) & (only.mc < 1e10)}
G = {}
for u, um in US.items():
    for th in (1.5, 2., 2.5, 3.):
        for side in (0, 1):
            for sg in ("s30", "both"): g = only[um & (only[sg].abs() > th)]; G[(u, th, side, sg)] = run(g, g[sg], rt=RT, side=side)
ks = list(G); X = np.column_stack([G[k_] for k_ in ks]); ch = np.zeros(T); pick = {}
for y in range(2015, 2027):
    p_ = m0 & (yr < y); s = X[p_].mean(0) / (X[p_].std(0) + 1e-9); j = int(s.argmax()); ch[yr == y] = X[yr == y, j]; pick[y] = ks[j]
print("versions in the grid", len(ks), "| all positive?", int((X[m0].mean(0) > 0).sum()), "| Sharpe of the grid: lowest %.2f median %.2f best %.2f" % tuple(np.percentile(X[m0].mean(0) / X[m0].std(0) * PY ** .5, (0, 50, 100)))); print("picked", pick)
def full(lab, o, y0=2015, per=False):
    m = m0 & (yr >= y0); a = o[m]; d = days[m]; act = a != 0; w = pd.Series(a, index=pd.to_datetime(d)); wk = w.groupby([w.index.isocalendar().year, w.index.isocalendar().week]).sum(); mo_ = w.groupby([w.index.year, w.index.month]).sum(); e = np.cumprod(1 + a); dd = (1 - e / np.maximum.accumulate(np.r_[1, e])[1:]).max(); yy = w.index.year; by = {int(b): round(100 * (np.exp(np.log1p(a[yy == b]).mean() * PY) - 1), 1) for b in np.unique(yy)}; best = max(by, key=by.get); nb = yy != best
    print(f"{lab:34s} CAGR %.1f Sharpe %.2f DD %.1f | t of active days %.1f (%d days) mean %+.1f bps green days %.0f%% weeks %.0f%% months %.0f%% worst day %.2f%% | without %d: %.1f" % (100 * (np.exp(np.log1p(a).mean() * PY) - 1), a.mean() / a.std() * PY ** .5, 100 * dd, a[act].mean() / a[act].std() * act.sum() ** .5, act.sum(), 1e4 * a[act].mean(), 100 * (a[act] > 0).mean(), 100 * (wk[wk != 0] > 0).mean(), 100 * (mo_[mo_ != 0] > 0).mean(), 100 * a.min(), best, 100 * (np.exp(np.log1p(a[nb]).mean() * PY) - 1)), flush=True)
    if per: print("   by year (percent a year in report months):", by, "months sampled a year", w.groupby([yy, w.index.month]).size().groupby(level=0).size().to_dict())
full("CHAIN 20 bps", ch, per=True)
def rechain(**kw):
    o = np.zeros(T)
    for y in pick: u, th, side, sg = pick[y]; g = only[US[u] & (only[sg].abs() > th) & (only.y == y)]; o += run(g, g[sg], side=side, **{**dict(rt=RT), **kw}) * (yr == y)
    return o
for lab, kw in (("10 bps", dict(rt=10e-4)), ("30 bps", dict(rt=30e-4)), ("40 bps (2x)", dict(rt=40e-4)), ("entry 09:32", dict(px="r_o32")), ("entry 09:35", dict(px="r_o35")), ("entry 09:45", dict(px="r_o45")), ("cap 0.05 a name", dict(cap=.05)), ("cap 0.20 a name", dict(cap=.2))): full("chain, " + lab, rechain(**kw))
print("fixed rule |s|>2, <$100m a day"); b = (only.dv < 1e8) & (A2 := only.s30.abs() > 2); g = only[b]; full("fixed", run(g, g.s30, rt=RT), 2013, True)
for lab, m_ in (("price $10+", only.pr >= 10), ("price under $10", only.pr < 10), ("Nasdaq-listed", only.nas), ("NYSE-listed", ~only.nas), ("$2bn+", only.mc >= 2e9), ("$0.7-2bn", only.mc < 2e9), ("one leader makes 0.8+", only.top > .8), ("same industry", only.same), ("other industry", ~only.same), ("own move < .5 sd so far", np.sign(only.s30) * only.g_o30 / only.sd < .5), ("leaders filed evening before", (only.sB / only.sg).abs() < .2), ("leaders filed in the morning", (only.sB / only.sg) > .8)): g = only[b & m_]; full("fixed, " + lab, run(g, g.s30, rt=RT), 2013)
g = only[b]; full("fixed long", run(g, g.s30, rt=RT, side=1), 2013); full("fixed short", run(g, g.s30, rt=RT, side=-1), 2013)
s = np.sign(g.s30); y = (s * g.r_o31).dropna(); y = y[y.abs() < .5]; print("trades", len(y), "names", g.q.nunique(), "days", g.t.nunique(), "win %.1f%% before costs, %.1f%% after 20 bps; average win %.2f%% loss %.2f%% mean %+.1f bps median %+.1f; trimmed 1%% %+.1f" % (100 * (y > 0).mean(), 100 * (y > RT).mean(), 100 * y[y > 0].mean(), 100 * y[y <= 0].mean(), 1e4 * y.mean(), 1e4 * y.median(), 1e4 * y[(y > y.quantile(.01)) & (y < y.quantile(.99))].mean()))
# names the minutes do not have
a = r[(r.dv < 1e8) & (r.sg.abs() > 2) & got[r.t]]; h = pd.Series(list(zip(a.t, a.q))).isin(set(zip(x.t, x.q))).values; ss = np.sign(a.sg); print("in the daily table but not in the minutes: %d of %d; first-print move %+.0f bps there, %+.0f where minutes exist" % ((~h).sum(), len(a), 1e4 * (ss * a.oc)[~h].clip(-.2, .2).mean(), 1e4 * (ss * a.oc)[h].clip(-.2, .2).mean()))
rng = np.random.default_rng(5); z = np.array([(o := run(g, rng.choice([-1., 1.], len(g)), rt=RT))[m0].mean() / o[m0].std() * PY ** .5 for _ in range(300)]); print("random sides, same names, days, costs: Sharpe mean %.2f, best of 300 %.2f" % (z.mean(), z.max())); c = v[(v.dv < 1e8) & v.t.isin(g.t.unique()) & (A_ < .5)]
z = []
for i in range(200): j = c.sample(len(g), random_state=i); z.append((o := run(j, np.sign(rng.permutation(g.s30.values)), rt=RT))[m0].mean() / o[m0].std() * PY ** .5)
print("random names with a weak link on the same days: Sharpe mean %.2f best %.2f" % (np.mean(z), np.max(z)))
out = pd.DataFrame({"date": days[m0 & (yr >= 2015)], "ret": ch[m0 & (yr >= 2015)]}); out.to_csv(D.parent / "returns_echo_chain.csv", index=False, float_format="%.6f"); f_ = pd.DataFrame({"date": days[m0], "ret": run(g, g.s30, rt=RT)[m0]}); f_.to_csv(D.parent / "returns_echo_fixed.csv", index=False, float_format="%.6f"); print("rows written", len(out), len(f_))
