from rebuild import *
import warnings; warnings.filterwarnings("ignore")
Z = pd.read_pickle(D / "rebuild.pkl"); S, al, fut, idx, close, names, v, c = (Z[k] for k in "S allowed fut idx close names v c".split())
rf = (close["^IRX"].reindex(idx).ffill().shift(1) / 100 / 252)["2010":]; sp = close["^SP500TR"].reindex(idx).ffill().pct_change()["2010":]
def line(n, x):
    q = stats(x); print(f"{n:40s} {q['cagr']:6.2f}% exS {exs(x, rf):.2f} dd {q['dd']:.1f} vol {x.std()*1587:.1f} | 2019+ {stats(x['2019':])['cagr']:.1f}% {exs(x['2019':], rf['2019':]):.2f}", flush=True)
def alpha(y, X):
    X = np.c_[np.ones(len(y)), X]; b = np.linalg.lstsq(X, y, rcond=None)[0]; u = (y - X @ b).values[:, None] * X; M = u.T @ u
    for l in range(1, 11): g = u[l:].T @ u[:-l]; M += (1 - l / 11) * (g + g.T)
    I = np.linalg.inv(X.T @ X); V = I @ M @ I; return round(b[0] * 25200, 1), round(b[0] / V[0, 0]**.5, 2), np.round(b[1:], 2)
def go(**k): return choose(S, al, fut, idx, **k)[0]
W = go(); r, h = book(W, fut, close); line("REBUILD", r); print(years(r)); W0 = W
line("S&P at same vol", rf + (sp - rf) * r.std() / sp.std()); q = (sp - rf)["2019":]; line("S&P 1x", sp); line("bills", rf + 1e-9 * sp)
y = pd.Series(r.values - rf.values, r.index); sx = (sp - rf); print("alpha/t/beta S&P", alpha(y, sx.values))
on = pd.Series(1., idx); rs, _ = book(on, fut, close, raw=True); line("always short, size .5", rs); print("alpha vs S&P + always-short", alpha(y, np.c_[sx, rs - rf]))
w = W0.clip(lower=0).round(1).shift(2)["2010":]; o = w > 0; sp_ = y.groupby((~o).cumsum()[o]).sum(); print("spells", len(sp_), "won", round((sp_ > 0).mean() * 100, 1), "best5 share", round(sp_.nlargest(5).sum() / sp_.sum(), 2), "mean w", round(w.mean(), 2), "days", int(o.sum()))
print("weight on worst futures days", {str(d.date()): (round(fut[d], 2), float(w[d])) for d in fut["2010":].nlargest(12).index})
print("weights, days before 2018-02-05:", W0["2018-01-25":"2018-02-08"].round(2).tolist())
b = r.groupby(r.index.year).apply(lambda g: (1 + g).prod()).idxmax(); line(f"without {b}", r[r.index.year != b])if 0 else print("without", b, stats(r[r.index.year != b]))
for n, k in {"2x cost": dict(cost=.001), "4x cost": dict(cost=.002), "day later": dict(lag=3), "same close t+1 earns t+1 (lag1)": dict(lag=1)}.items(): line(n, book(W0, fut, close, **k)[0])
line("floor each choice", book(go(floor_each=True), fut, close)[0])
line("selection cost .1%", book(go(cost=.001), fut, close)[0])
for t in (.005, .01, .05, .1, .25): line(f"keep best {t:.1%}", book(go(top=t), fut, close)[0])
for d in (8, 15, 22): line(f"refit on day {d}", book(go(day=d), fut, close)[0])
line("selection start 2007-09", book(go(start="2007-09-01"), fut, close)[0])
wn = W0.round(1); r2, _ = book(wn, fut, close, raw=True); line("no floor (long too)", r2)
m = np.array([n[1] in ("c21", "c63") for n in names]); line("sector corr only", book(choose(S[:, m], al[m], fut, idx)[0], fut, close)[0])
nov = al.copy(); nov = pd.DatetimeIndex(["1900-01-01"] * len(al)); line("back-history allowed", book(choose(S, nov, fut, idx)[0], fut, close)[0])
sv = []; 
for a in v:
    for s0, l0 in itertools.product((1, -1), (.3, .4, .5, .6, .7)):
        g = ((v[a] > l0) if s0 == 1 else (v[a] <= l0)).values.astype("int8"); sv += [g, -g]
Sv = np.array(sv).T; 
for t in (.05, .1): rv = book(choose(Sv, pd.DatetimeIndex(["1900"] * 80), fut, idx, top=t)[0], fut, close)[0]; line(f"VIX key alone, best {t:.0%}", rv); q = rf + (rv - rf) * r.std() / rv.std(); print("   extra of two keys over one at equal vol", alpha(pd.Series((r - q).values, r.index), np.zeros((len(r), 0))))
pd.to_pickle((W0, r), D / "main.pkl")
x = close["SVXY"].pct_change(fill_method=None); lev = np.where(x.index > "2018-02-27", .5, 1); gap = (x + lev * fut.reindex(x.index)).dropna()["2011-10-11":]; print("SVXY minus model, biggest gaps", gap.abs().nlargest(5).round(3).to_dict(), "zero-change days", int((x["2011-10-11":] == 0).sum()))
