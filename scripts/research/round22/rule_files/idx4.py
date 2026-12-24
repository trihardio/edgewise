"""The Leaders rule file as a file alone: the app has no 'strongest first', so same-day candidates come in random order (mean of 10 accounts,
never rebalanced between them). Rolling choice over gate, strength floor, nearness to the high and trail; then the same for the other state files."""
import itertools

from idx_grid import *  # noqa: F403

m = panel(); T = Table(m); g, X, a14, S = prepare(m); z = exit_lines(m); days = T.days; i10 = days.searchsorted(pd.Timestamp("2010-01-01")); dd = days[i10:]; yr = dd.year.to_numpy(); SEEDS = range(10)
sh = lambda q: np.nan_to_num(q.mean(0) / np.where(q.std(0) > 0, q.std(0), np.inf) * 242 ** .5); f = lambda s: {k: round(float(v), 2) for k, v in stats(s).items()}
C = m["C"].to_numpy(float); Cf = m["C"].ffill(); hi = Cf.rolling(250, min_periods=250).max().to_numpy(float); liq = m["liq"].to_numpy(); r5 = (Cf / Cf.shift(5) - 1).to_numpy(float); trend = (z["ma50"] > z["ma200"]) & (C > z["ma50"]) & (r5 < .2)
plain = dict(tstop=None, soft=None, be=None, parts=[], locks=[], trail=None, stp=None); names = list(itertools.product(["none", "notbear", "br40", "br50"], [1., 2., 3., 4.], [.9, .95], EXITS[2:4])); R, N_, W, RR = [], [], [], []
for n in names:
    e = trend & (C >= n[2] * hi) & (S > n[1]) & g[n[0]][:, None]; t = trades(T, dict(ent=e, xl=X[n[3]][0], sd=X[n[3]][1] * a14), plain, every=True); r = []
    for i in SEEDS: s, k = account(T, t, seed=i, slots=10, wmax=.1, risk=9., detail=True); r.append(s.to_numpy())
    E = np.cumprod(1 + np.array(r), 1).mean(0); R.append(np.diff(E, prepend=1.) / np.append(1., E[:-1])); N_.append(float((e & liq).sum(1)[i10:].mean())); W.append(float((k.ret > 0).mean())); RR.append(float(k.R.mean()))
R = np.array(R).T; ch, pk = [], {}
for y in range(2013, 2027): p = int(sh(R[yr < y]).argmax()); pk[y] = names[p]; ch.append(R[yr == y, p])
s = pd.Series(np.concatenate(ch), dd[yr >= 2013], name="ret"); print("file alone, random order, rolling:", f(s), "2022 on", f(s["2022":]), {y: round(float(v), 1) for y, v in years(s).items()}, "without 2025", f(s[s.index.year != 2025]), "\n   picks", pk)
fin = int(sh(R).argmax()); print("next", names[fin], f(pd.Series(R[:, fin], dd)), "2013 on", f(pd.Series(R[yr >= 2013, fin], dd[yr >= 2013])), "candidates a day", round(N_[fin], 1), "win", round(W[fin], 2), "R", round(RR[fin], 2)); s.rename_axis("date").to_csv(HERE / "returns_leaders_file_random_order.csv")
print("by strength floor: mean over the other settings, a year 2013 on, Sharpe, 2022 on, candidates a day")
for q in (1., 2., 3., 4.): ix = [i for i, n in enumerate(names) if n[1] == q]; print("  ", q, *(np.round(np.mean([[*[f(pd.Series(R[yr >= 2013, i], dd[yr >= 2013]))[k] for k in ("cagr", "sh", "dd")], f(pd.Series(R[yr >= 2022, i], dd[yr >= 2022]))["cagr"], N_[i]] for i in ix], 0), 2)))
for ax, vals in ((0, ["none", "notbear", "br40", "br50"]), (2, [.9, .95]), (3, EXITS[2:4])):
    for v in vals: ix = [i for i, n in enumerate(names) if n[ax] == v]; print("  ", v, *(np.round(np.mean([[f(pd.Series(R[yr >= 2013, i], dd[yr >= 2013]))[k] for k in ("cagr", "sh", "dd")] for i in ix], 0), 2)))
for co in (2.,):
    n = names[fin]; e = trend & (C >= n[2] * hi) & (S > n[1]) & g[n[0]][:, None]; t = trades(T, dict(ent=e, xl=X[n[3]][0], sd=X[n[3]][1] * a14), plain, every=True, cost=co); print("2027 pick at double costs", [f(account(T, t, seed=i, slots=10, wmax=.1, risk=9.)["2013":])["cagr"] for i in range(3)])
