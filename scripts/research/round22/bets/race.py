"""Idea E: the coin race (which of five coins gains most in 15 minutes). race.py nov|dec"""
from lib import *
nov = sys.argv[1] == "nov"; N = ["BTC", "ETH", "SOL", "XRP", "HYPE"]; l = lists("KXCRYPTOLEAD15M"); l = l[(l.c < "2026-12-01") == nov]; l = l[(l.c >= "2026-11-02") & (l.c < "2026-12-24")]
q = quotes("lead", l); q["n"] = q.t.str.split("-").str[-1]; q["ev"] = q.t.str.rsplit("-", n=1).str[0]; q = q.join(l[["yes", "c", "o"]].rename(columns={"o": "op"}), on="t"); s = q.groupby("ev").n.nunique(); print("events", len(s), s.value_counts().to_dict(), "winners", l.groupby(l.index.str.split("-").str[-1]).yes.mean().round(3).to_dict())
g = q[(q.k >= 1) & (q.k <= 14)].groupby(["ev", "k"]); e = g.agg(n=("t", "size"), A=("ask", "sum"), B=("bid", "sum"), c=("c", "first")); fa = g.ask.apply(lambda x: fee(x).sum()); fb = g.bid.apply(lambda x: fee(x).sum()); e = e[e.n == 5]
print("sum of asks / bids by minute\n", e.groupby("k")[["A", "B"]].mean().round(3).T.to_string()); ya = 1 - e.A - fa; na = e.B - 1 - fb
for n, x in (("buy all five YES", ya), ("buy all five NO", na)): h = x[x > 0]; print(n, "minutes with a sure gain", len(h), "of", len(x), "mean gain c", round(100 * h.mean(), 2), "events", h.index.get_level_values(0).nunique())
P = {}
for n in N:
    p = grid(pd.read_parquet(D / f"data/perp_{n}USDT.parquet")); r = np.log(p.close).diff(); P[n] = (np.log(p.close), np.log((p.open + p.high + p.low + p.close) / 4), r)
R = pd.DataFrame({n: P[n][2] for n in N}); ops = l.groupby("o").size().index; S = np.sqrt((R ** 2).rolling(60).mean() * .5 + (R ** 2).rolling(1440, min_periods=600).mean() * .5); CR = R.rolling(720, min_periods=300).corr(); rg = np.random.default_rng(0); E = rg.standard_normal((4000, 5)); out = []
for o in ops:
    try: L = np.linalg.cholesky(CR.loc[o].to_numpy() + 1e-6 * np.eye(5))
    except (KeyError, np.linalg.LinAlgError): continue
    sd = S.loc[o].to_numpy()
    for k in range(1, 14):
        t = o + pd.Timedelta(minutes=k); x = np.array([P[n][0].get(t, np.nan) - P[n][1].get(o, np.nan) for n in N])
        if np.isnan(x).any(): continue
        w = (x + (E @ L.T) * sd * (15 - k - .6) ** .5).argmax(1); out += [(o, k, n, (w == i).mean()) for i, n in enumerate(N)]
m = pd.DataFrame(out, columns=["op", "k", "n", "P"]); j = q.merge(m, on=["op", "k", "n"]); j = j[(j.bid > 0) & (j.ask < 1)].copy(); j["mid"] = (j.bid + j.ask) / 2; j["lm"], j["lp"] = lg(j.mid), lg(j.P); print("rows", len(j), "spread", round(100 * (j.ask - j.bid).mean(), 2), "log loss quote", round(loss(j.mid, j.yes).mean(), 4), "race model", round(loss(j.P, j.yes).mean(), 4))
j["w"] = j.c.dt.to_period("W-SUN").dt.start_time; j["X"] = np.nan; f = D / "data/race_nov.parquet"; old = pd.read_parquet(f) if not nov else j[:0]; a = pd.concat([old, j]) if len(old) else j; a = a.reset_index(drop=True); a["g"] = pd.cut(a.k, [0, 4, 7, 10, 13], labels=False)
for w in sorted(a.w.unique())[1:]:
    for gg in range(4): tr = a[(a.w < w) & (a.g == gg)]; te = a.index[(a.w == w) & (a.g == gg)]; a.loc[te, "X"] = logit.prob(logit.fit(tr[["lm", "lp"]], tr.yes, 5.), a.loc[te, ["lm", "lp"]]) if len(te) else np.nan
if nov: j.to_parquet(f)
j = a[(a.c < "2026-12-01") == nov].dropna(subset=["X"]); print("gain of quote+model over quote 1e-4", round((loss(j.mid, j.yes) - loss(j.X, j.yes)).mean() * 1e4, 1))
for x, y in ((1, 4), (5, 7), (8, 13)):
    z = j[j.k.between(x, y)]
    for ed in (.01, .02, .04): line(f"race k {x}-{y} edge {ed}", bets(z, ed), "n")
    line("   a minute later", bets(z, .02, late=True))
    b = z.copy(); y1 = b[(b.X - b.bid > .02)]
for (x, y) in ((0, .05), (.05, .1), (.1, .2), (.2, .4), (.4, .7), (.7, 1)):
    z = a[((a.c < "2026-12-01") == nov) & (a.mid > x) & (a.mid <= y)]; print(f"price {x}-{y}: n {len(z)} YES {100 * (z.yes - z.ask - fee(z.ask)).mean():+.1f}c NO {100 * (z.bid - z.yes - fee(z.bid)).mean():+.1f}c")
