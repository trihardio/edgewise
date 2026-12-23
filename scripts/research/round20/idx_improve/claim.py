"""The claimed book: the one-line vote book with no stock over 10% of the account. Every number in report.md comes from here, final.py, luck.py or simple.py."""
from simple import *; from luck import rnd; import subprocess, sys
A, B = votesS("L", 40), vN(20)[0]; W = joined(A, B); C10 = dict(smax=.1); q1 = lambda W, **k: q(W, **{**C10, **k})
r, t, i = run([], W=W, full=True, **C10, **KW); r, i = r["2011":], i["2011":]; full("IDX VOTE BOOK", r); r.rename("ret").rename_axis("date").to_csv(ME / "returns_idx_vote_book.csv", float_format="%.6f"); np.save(ME / "data/W_claim.npy", W)
show("stock cap 100%", q(W), False); show("stock cap 12%", q(W, smax=.12), False); t = t[t.tin >= at("2011-01-01")]; z = t.sort_values("ret"); print(f"   invested {i.inv.mean():.2f}, names {i.npos.mean():.1f}, turnover a year {i.turn.mean() * 243:.1f}, trades {len(t)}, win {100 * (t.ret > 0).mean():.0f}%, mean {100 * t.ret.mean():.1f}%, median {100 * t.ret.median():.1f}%, held {(t.tout - t.tin).median():.0f} sessions, entry days {t.tin.nunique()}, months positive {100 * ((1 + r).resample('ME').prod() > 1).mean():.0f}%, worst month {100 * ((1 + r).resample('ME').prod() - 1).min():.0f}%, worst day {100 * r.min():.1f}%")
e = (1 + r).cumprod(); d = e / e.cummax() - 1; o = []
for _ in range(5): x = d.idxmin(); s = e[:x].idxmax(); u = e[x:][e[x:] >= e[s]]; u = u.index[0] if len(u) else e.index[-1]; o.append(f"{s.date()} to {x.date()} {100 * d[x]:.0f}% (back {u.date()})"); d = d.drop(d[s:u].index)
print("falls:", o)
for n, k in (("Rp 1 bn", dict(cap=1e9)), ("Rp 5 bn", dict(cap=5e9)), ("sells 10% of a day, impact .5", dict(sadv=.1, imp=.5)), ("  same, Rp 1 bn", dict(sadv=.1, imp=.5, cap=1e9)), ("  same, Rp 5 bn", dict(sadv=.1, imp=.5, cap=5e9)), ("one session late", dict(lag=1)), ("no bills", dict(rate=0.)), ("2x costs", dict(k=2.))): show(n, q1(W, **k), n in ("Rp 1 bn", "2x costs"))
W2 = joined(votesS("L", 40, 2.), vN(20, 2.)[0]); full("2x costs, voters chosen at 2x", q1(W2, k=2.)); full("  2x, trading band 2.5%", q1(W2, k=2., band=.025), False)
y = years(q1(W, k=2.)); b = max(y, key=y.get); print("2x without best year", st(q1(W, k=2.)[lambda s: s.index.year != b])["cagr"])
L1, N1 = (q(np.load(ME / f"data/W_plain_{x}_only_no_overlay.npy")) for x in "LN"); R19 = ME.parents[1] / "round19"; rd = lambda f: (lambda d: pd.Series(d.iloc[:, 1].to_numpy(float), pd.to_datetime(d.iloc[:, 0])))(pd.read_csv(R19 / f)).reindex(r.index).fillna(0)
S_ = {"Leaders voters alone": L1, "Neural voters alone": N1, "52-week Leaders (reviewer)": rd("review_idx52w/returns_rebuilt_best_40.csv"), "Leaders Five (reviewer)": rd("review_idx52w/returns_rebuilt_five_pyramid.csv"), "Neural Rank (reviewer)": rd("review_ml_idx/returns_rebuilt_neural_rank_book.csv"), "Neural Three (reviewer)": rd("review_ml_idx/returns_rebuilt_neural_three.csv"), "Trend State (reviewer)": rd("review_rescue_stocks/returns_trend_splice.csv")}
v = r.to_numpy(); n = len(v); gg = np.random.default_rng(7); I = (gg.integers(0, n - 40, (2000, n // 40 + 1))[:, :, None] + np.arange(40)).reshape(2000, -1)[:, :n]; bl = BL.reindex(r.index)
def sm(x): e = np.cumprod(1 + x[I], 1); return e[:, -1] ** (243 / n) - 1, 1 - (e / np.maximum.accumulate(np.maximum(e, 1), 1)).min(1)
c0, d0 = sm(v)
for k, x in S_.items():
    c1, d1 = sm(x.to_numpy()); lo, hi = 0., 3.
    for _ in range(30): a = (lo + hi) / 2; lo, hi = (a, hi) if dd(a * x + (1 - a) * bl) < dd(r) else (lo, a)
    print(f"{k:28s} {cagr(x):5.1f}% fall {dd(x):4.1f} MAR {cagr(x) / dd(x):.2f} | at the same fall {cagr(lo * x + (1 - lo) * bl):5.1f}% against {cagr(r):.1f}% | draws with more return per fall {100 * np.mean(c0 / d0 > c1 / d1):.0f}%, smaller fall {100 * np.mean(d0 < d1):.0f}% | corr {r.corr(x):.2f}", flush=True)
e = np.cumprod(1 + v[I[:, :1215]], 1); f5 = 1 - (e / np.maximum.accumulate(np.maximum(e, 1), 1)).min(1); print(f"bootstrap: worst fall in 16 years median {100 * np.median(d0):.0f}%, 95th {100 * np.percentile(d0, 95):.0f}%; five years: fall over 20% {100 * np.mean(f5 > .2):.0f}%, over 30% {100 * np.mean(f5 > .3):.1f}%, half {100 * np.mean(f5 > .5):.2f}%")
s = pd.Series(m("X"), IDX).pct_change().reindex(r.index).fillna(0); show("IHSG at the book's volatility", s * r.std() / s.std(), False)
def famr(sf, b, M):
    X = np.zeros((T, N), "float32"); V = voters(b, M)
    for nn in sorted({x for y, u in V.items() if y <= YR[-1] for x in u}): run([w(sf(ver(b, nn), nn), 1., mult=S2)], start="2009-12-01", wout=X, wscale=np.array([(1. / len(V[y]) if nn in V.get(y, []) else 0.) for y in YR]))
    return X
for any_, k in ((False, 20), (True, 10)):
    o = np.array([[cagr(x), x.mean() / x.std() * 243 ** .5, dd(x), cagr(x) / dd(x)] for x in (q1(joined(famr(sf, "L", 40), vN(20, f=sf)[0])) for sf in (rnd(100 + s, any_) for s in range(k)))]); print("random names,", "any tradable" if any_ else "from the rules' own lists", "| cagr sharpe fall MAR: median", np.median(o, 0).round(2).tolist(), "best return per fall", o[:, 3].max().round(2), "best return", o[:, 0].max().round(1), flush=True)
H = np.zeros((T, N), "float32"); run([], W=W, wout=H, **C10, **KW); j = np.argsort(-H[-1])[:12]; print("held on", IDX[-1].date(), {str(COLS[x])[4:]: round(100 * float(H[-1, x]), 1) for x in j if H[-1, x] > 0}, "targets", {str(COLS[x])[4:]: round(100 * float(min(W[-1, x], .1)), 1) for x in np.argsort(-W[-1])[:12] if W[-1, x] > 0}, "breadth", round(float(BR[-1]), 2)); print("voters for 2027:", len(voters("L", 40)[2027]), vN(20)[1][2027][:4])
