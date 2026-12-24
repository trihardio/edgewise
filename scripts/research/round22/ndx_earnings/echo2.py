"""ECHO BOOK with the learned score (ra9.py). Trade a name when the predicted move (first print to close) is over a bar; bar and universe are picked each year on the DAILY table of earlier years with 35 bps taken off; the result is measured on real minutes: first trade of 09:31 to 15:59, net beta hedged with QQQ.
Costs a round trip on the stock: 20 bps base, 10 / 30 / 40 beside it; QQQ 5 bps a side. Writes returns_echo2_*.csv."""
import echo
from echo import *
q9 = pd.read_parquet(D / "ra9.parquet"); q9["ss"] = np.sign(q9.sg); q9 = q9[np.isfinite(q9.g0)]; m0 = got & REP; PY = 168; col = [c for c in cols if c not in ("t", "q")]; q9 = q9.merge(x[["t", "q"] + col], on=["t", "q"], how="left"); q9["r_first"] = q9.oc
UU = {"<50m": q9.dv < 5e7, "<100m": q9.dv < 1e8, "<100m $10+": (q9.dv < 1e8) & (q9.pr >= 10), "<200m": q9.dv < 2e8}; TH = (25, 35, 45, 60); GD = {}; GM = {}
for u, um in UU.items():
    for th in TH: g = q9[um & (q9.g0 > th)]; GD[(u, th)] = run(g, g.ss, px="r_first", rt=35e-4); GM[(u, th)] = run(g, g.ss, rt=20e-4)
ks = list(GD); XD = np.column_stack([GD[k_] for k_ in ks]); pick = {}; ch = np.zeros(T)
for y in range(2015, 2027): p_ = (yr >= 2013) & (yr < y); j = int((XD[p_].mean(0) / XD[p_].std(0)).argmax()); pick[y] = ks[j]; ch[yr == y] = GM[ks[j]][yr == y]
def full(lab, o, y0=2015, per=False, m=None):
    m = (m0 if m is None else m) & (yr >= y0); a = o[m]; d = days[m]; act = a != 0; w = pd.Series(a, index=pd.to_datetime(d)); ic = w.index.isocalendar(); wk = w.groupby([ic.year.values, ic.week.values]).sum(); mo_ = w.groupby([w.index.year, w.index.month]).sum(); e = np.cumprod(1 + a); dd = (1 - e / np.maximum.accumulate(np.r_[1, e])[1:]).max(); yy = w.index.year.values; by = {int(b): round(float(100 * (np.exp(np.log1p(a[yy == b]).mean() * PY) - 1)), 1) for b in np.unique(yy)}; nb = yy != max(by, key=by.get)
    print(lab.ljust(30), "CAGR %.1f Sh %.2f DD %.1f | %d active days, mean %+.1f bps t %.1f | green days %.0f%% weeks %.0f%% months %.0f%% worst day %.2f%% | without best year %.1f" % (100 * (np.exp(np.log1p(a).mean() * PY) - 1), a.mean() / a.std() * PY ** .5, 100 * dd, act.sum(), 1e4 * a[act].mean(), a[act].mean() / a[act].std() * act.sum() ** .5, 100 * (a[act] > 0).mean(), 100 * (wk[wk != 0] > 0).mean(), 100 * (mo_[mo_ != 0] > 0).mean(), 100 * a.min(), 100 * (np.exp(np.log1p(a[nb]).mean() * PY) - 1)), flush=True)
    if per: print("   by year, % a year in report months:", by, "| months sampled:", w.groupby([yy, w.index.month.values]).size().groupby(level=0).size().to_dict())
print("months of minutes", len(fs), "sessions", int(m0.sum()), "| grid Sharpe on minutes at 20 bps: low %.2f median %.2f best %.2f" % tuple(np.percentile([GM[k_][m0].mean() / GM[k_][m0].std() * PY ** .5 for k_ in ks], (0, 50, 100)))); print("picked", pick)
full("CHAIN 20 bps", ch, per=True)
def rc(**kw):
    o = np.zeros(T)
    for y in pick: u, th = pick[y]; g = q9[UU[u] & (q9.g0 > th) & (q9.y == y)]; o += run(g, g.ss, **{**dict(rt=20e-4), **kw})
    return o
for lab, kw in (("10 bps", dict(rt=10e-4)), ("30 bps", dict(rt=30e-4)), ("40 bps", dict(rt=40e-4)), ("60 bps", dict(rt=60e-4)), ("first print 09:30", dict(px="r_o30")), ("09:32", dict(px="r_o32")), ("09:35", dict(px="r_o35")), ("09:45", dict(px="r_o45")), ("long only", dict(side=1)), ("short only", dict(side=-1)), ("cap 0.05", dict(cap=.05)), ("cap 0.2", dict(cap=.2)), ("QQQ at 2 bps", dict(hc=2e-4))): full("chain " + lab, rc(**kw))
g = pd.concat([q9[UU[pick[y][0]] & (q9.g0 > pick[y][1]) & (q9.y == y)] for y in pick]); g = g[np.isfinite(g.r_o31) & (g.r_o31.abs() < .5)]
for lab, m_ in (("$2bn+", g.mc >= 2e9), ("$0.7-2bn", g.mc < 2e9), ("$20m+ a day", g.dv >= 2e7), ("$5-20m a day", g.dv < 2e7), ("price $10+", g.pr >= 10), ("price under $10", g.pr < 10), ("Nasdaq", g.nas), ("NYSE", ~g.nas), ("swing under 2.5% a day", g.sd < .025), ("swing 2.5%+", g.sd >= .025)): full("only " + lab, run(g[m_], g[m_].ss, rt=20e-4))
yv = g.ss * g.r_o31; print("trades", len(g), "names", g.q.nunique(), "days", g.t.nunique(), "names a day %.0f" % (len(g) / g.t.nunique()), "| win before costs %.1f%%, after 20 bps %.1f%%, average win %.2f%% loss %.2f%%, mean %+.1f median %+.1f trimmed %+.1f bps, daily swing of the names %.1f%%, median price $%.0f, median $%.0fm a day" % (100 * (yv > 0).mean(), 100 * (yv > 20e-4).mean(), 100 * yv[yv > 0].mean(), 100 * yv[yv <= 0].mean(), 1e4 * yv.mean(), 1e4 * yv.median(), 1e4 * yv[(yv > yv.quantile(.01)) & (yv < yv.quantile(.99))].mean(), 100 * g.sd.mean(), g.pr.median(), g.dv.median() / 1e6))
rng = np.random.default_rng(5); z = [(o := run(g, rng.choice([-1., 1.], len(g)), rt=20e-4))[m0].mean() / o[m0].std() * PY ** .5 for _ in range(300)]; print("random sides on the same names and days: Sharpe mean %.2f best of 300 %.2f" % (np.mean(z), np.max(z)))
c = q9[q9.t.isin(g.t.unique()) & (q9.dv < 1e8) & (q9.g0 < 15) & np.isfinite(q9.r_o31) & (q9.sd >= .02)]; z = []
for i in range(200): j = c.sample(min(len(g), len(c)), random_state=i); o = run(j, j.ss, rt=20e-4); z.append(o[m0].mean() / o[m0].std() * PY ** .5)
print("names the score does not want, own side, same days: Sharpe mean %.2f best of 200 %.2f" % (np.mean(z), np.max(z)))
mi_ = q9[got[q9.t] & (q9.dv < 1e8) & (q9.g0 > 35)]; h = np.isfinite(mi_.r_o31); print("wanted but without minutes: %d of %d; first print to close there %+.0f bps, with minutes %+.0f" % ((~h).sum(), len(mi_), 1e4 * (mi_.ss * mi_.oc)[~h].clip(-.2, .2).mean(), 1e4 * (mi_.ss * mi_.oc)[h].clip(-.2, .2).mean()))
# the whole calendar from the daily table: fills at the first print, less what 09:31 costs on the minutes, less 20 bps
loss = float((g.ss * (g.oc - g.r_o31)).clip(-.05, .05).mean()); fd = np.zeros(T)
for y in pick: u, th = pick[y]; a = q9[UU[u] & (q9.g0 > th) & (q9.y == y)]; fd += run(a, a.ss, px="r_first", rt=20e-4 + loss)
PY = 252; full("ALL DAYS, daily table - %.0f bps" % (1e4 * loss), fd, per=True, m=np.ones(T, bool)); pd.DataFrame({"date": days[yr >= 2015], "ret": fd[yr >= 2015]}).to_csv(D.parent / "returns_echo2_all_days.csv", index=False, float_format="%.6f")
s_ = m0 & (yr >= 2015); pd.DataFrame({"date": days[s_], "ret": ch[s_]}).to_csv(D.parent / "returns_echo2_minutes.csv", index=False, float_format="%.6f"); print("same months, daily-table version against minutes: corr %.2f, mean a day %.2f and %.2f bps" % (np.corrcoef(fd[s_], ch[s_])[0, 1], 1e4 * fd[s_].mean(), 1e4 * ch[s_].mean()))
