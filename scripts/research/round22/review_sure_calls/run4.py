"""After reading the lab's code: its inputs against mine, scares behind the signal really traded, always-short with the same cap, neighbours, checks of the printed figures."""
from run2 import *
RS = Path(__file__).resolve().parents[2]
v = pd.read_parquet(RS / "round21/index_options/data/volpx.parquet").reset_index(); v["Date"] = pd.to_datetime(v.Date); lu = v[v.t == "UVXY"].set_index("Date")["Adj Close"].dropna().pct_change()
q = pd.read_parquet(RS / "round21/index_options/data/panel.parquet", columns=["VIX", "VIX3M", "rf", "vx"]); q.index = pd.to_datetime(q.index)
print("UVXY return gap lab/mine: max", round((lu - x.r).loc["2011-10-05":END].abs().max(), 5), "| vx corr with my index", round(q.vx.corr(x.ix), 4), "slope", round(np.polyfit(*pd.concat([x.ix, q.vx], axis=1).dropna()["2006-07":"2011-10-04"].values.T, 1)[0], 3))
m = pd.concat([x.ix, q.vx], axis=1).dropna()["2006-07":"2011-10-04"]; print("  sum log by year mine", np.log1p(m.ix).groupby(m.index.year).sum().round(3).to_dict(), "lab", np.log1p(m.vx).groupby(m.index.year).sum().round(3).to_dict())
print("  VIX3M/VIX/rf gaps", [(c, round((q[c] - x[d]).abs().max(), 4)) for c, d in (("VIX3M", "v3"), ("VIX", "vix"), ("rf", "rf"))])
for a, b in (("2011-10-05", "2014"), ("2015", "2018-02-26"), ("2018-03-01", END)):   # bad bars: UVXY against VIXY, same closing time
    z = x[a:b]; k = 2 if b < "2018-03" else 1.5; g = z.r - k * z.vixy; print(a, "UVXY on VIXY slope", round(np.polyfit(z.vixy.fillna(0), z.r.fillna(0), 1)[0], 3), "corr", round(z.r.corr(z.vixy), 4), "worst gaps", g[g.abs() > .05].round(3).rename(lambda t: str(t.date())).to_dict())
base, p, R, W = full(x); rf = x.rf; sg = signals(x); ex = base - rf.reindex(base.index); yy = x.index.year
w = pd.Series(np.concatenate([W[yy == Y, p[Y]] for Y in range(2009, 2027)]), x.index[yy >= 2009])[:END]
print("share of days with a short open, by year", (100 * (w > 1e-9).groupby(w.index.year).mean()).round(0).to_dict(), "all", round(100 * (w > 1e-9).mean()))
for n in ("V20", "V25T"):
    d = np.flatnonzero(sg[n].values); s = d[np.r_[True, np.diff(d) > 42]]; print(n, "days", len(d), "scares (42 quiet sessions)", len(s), [str(x.index[i].date()) for i in s]); print("   days by year", pd.Series(1, x.index[d]).groupby(x.index[d].year).sum().to_dict())
d = np.flatnonzero(sg["V25T"].values); cl = np.cumsum(np.r_[0, np.diff(d) > 42]); tot = 1e4 * np.log1p(ex).sum(); print("gain over bills in the chain, points of log, all", round(tot / 100, 1))
for c in range(cl.max() + 1):
    s2 = {k: f.copy() for k, f in sg.items()}; s2["V25T"].iloc[d[cl == c]] = False
    SG = np.array([s2["V25T"].values] * 75).T; H = np.array([h for _, h, _ in keys]); C = np.array([c_ for *_, c_ in keys]); R2, _ = many(x, SG, H, C)
    r2 = pd.Series(np.concatenate([R2[yy == Y, p[Y]] for Y in range(2009, 2027)]), x.index[yy >= 2009])[:END]; e2 = r2 - rf.reindex(r2.index); print("  without scare", x.index[d[cl == c][0]].date(), "days", (cl == c).sum(), "gain lost", round((tot / 100 - 100 * np.log1p(e2).sum()), 1), "sharpe left", round(float(sharpe(e2)), 2), "2012+", round(float(sharpe(e2["2012":])), 2))
mk = x.spy - rf


def alpha(e, a, b=END):
    z = pd.concat([e, mk], axis=1).dropna()[a:b].values; X = np.c_[np.ones(len(z)), z[:, 1]]; c, *_ = np.linalg.lstsq(X, z[:, 0], rcond=None); u = X * (z[:, 0] - X @ c)[:, None]
    S = u.T @ u + sum((1 - l / 22) * (u[l:].T @ u[:-l] + u[:-l].T @ u[l:]) for l in range(1, 22)); i = np.linalg.inv(X.T @ X); return f"alpha {c[0]*25200:.2f} t {c[0]/(i@S@i)[0,0]**.5:.2f} beta {c[1]:.3f}"


print("ALWAYS SHORT at a constant share, resized every evening, same costs")
for k in (.01, .02, .05):
    dr = k * x.r.fillna(0).abs(); con = rf - k * (x.r.fillna(0) + .08 / 252) - .001 * dr; con = con["2009":END]; show(f"  {k:.0%}", con); print("     ", alpha(con - rf.reindex(con.index), "2009"), "| 2012+", alpha(con - rf.reindex(con.index), "2012"))
one = many(x, np.ones((len(x), 5), bool), np.full(5, 63), np.array(CAPS))[0]
print("claim", alpha(ex, "2009"), "| 2012+", alpha(ex, "2012"))
for Y in ("2009", "2012"):
    c1 = (rf - .01 * (x.r.fillna(0) * 1.001 + .08 / 252))[Y:END]; e1 = c1 - rf.reindex(c1.index); s = ex[Y:]; kk = s.std() / e1.std(); g = (1 + kk * e1 + rf.reindex(e1.index)).cumprod(); print(Y, "at equal swings: claim over bills", round(s.mean() * 25200, 2), "always short", round(kk * e1.mean() * 25200, 2), f"({kk:.1f}% short) fall", round(100 * (1 - g / g.cummax()).max(), 1), "| S&P", round(mk[Y:END].mean() / mk[Y:END].std() * s.std() * 25200, 2))
E_ = R - rf.values[:, None]; s12 = sharpe(E_[x.index >= "2012"]); print("75 versions 2012+: median Sharpe", round(np.median(s12), 2), "best", round(s12.max(), 2), "positive", (s12 > 0).sum()); print({k: round(np.median(s12[[i for i, z in enumerate(keys) if z[0] == k]]), 2) for k in sg}, {h: round(np.median(s12[[i for i, z in enumerate(keys) if z[1] == h]]), 2) for h in HS})
print("neighbours of the 2027 pick, Sharpe over bills 2009+ / 2012+")
for lv in (20, 22, 24, 25, 26, 28, 30):
    print("  VIX>", lv, [(f, *[round(float(sharpe((book(x, (x.vix > lv) & (x.vix < f * x.v3), 252, .05)[0] - rf.values)[(x.index >= a) & (x.index <= END)])), 2) for a in ("2009", "2012")]) for f in (.9, .93, .95, .97, 1.0)])
print("no cap, V20T 126, 2006-07 on: fall", stats(pd.Series(book(x, sg["V20T"], 126, 99.)[0], x.index)[:END], x)["dd"], "| V25T 252", stats(pd.Series(book(x, sg["V25T"], 252, 99.)[0], x.index)[:END], x)["dd"])
lab = pd.read_csv(Path(__file__).parents[1] / "sure_calls/returns_after_a_scare.csv", index_col=0, parse_dates=True).ret; le = lab - q.rf.reindex(lab.index)
for f in ("D", "W", "ME", "QE", "YE"):
    a = lab if f == "D" else (1 + lab).resample(f).prod() - 1; b = le if f == "D" else le.resample(f).sum(); on = b.abs() > 1e-5
    print("lab csv", f, "green", round(100 * (a > 0).mean()), "over bills", round(100 * (b > 1e-9).mean()), "| periods with a real position", int(on.sum()), "of", len(b), "green over bills in those", round(100 * (b[on] > 0).mean()), "worst", round(100 * a.min(), 2), a.idxmin().date())
print("bills alone", stats(rf["2009":END], x)["cagr"], "lab over bills by year", (100 * le.groupby(le.index.year).sum()).round(3).to_dict())
print("today", x.vix.iloc[-1], x.v3.iloc[-1], "UVXY jumps +100% on a 5% short:", -5.0, "%; biggest one-day UVXY", (100 * x.r["2009":]).nlargest(4).round(0).rename(lambda t: str(t.date())).to_dict())
