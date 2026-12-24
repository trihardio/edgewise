"""Frozen part twelve, read once: hourly metals and oil ladders priced from Binance and the last settled hour. hourly_read.py"""
from hourly import *
def panel(s):
    L = pick(s).set_index("t"); q = pd.read_parquet(D / f"data/hourly_{s}.parquet").drop_duplicates(["t", "ts"]); q = q[q.t.isin(L.index)]; p = grid(pd.read_parquet(D / f"data/perp_{P[s]}.parquet")[["open", "high", "low", "close", "qv", "tb"]]); C = np.log(p.close.ffill()); r = C.diff(); S = np.sqrt((r ** 2).rolling(60, min_periods=30).mean() * .5 + (r ** 2).rolling(1440, min_periods=600).mean() * .5); R = []
    for t, g in q.groupby("t"): g = g.set_index("ts").sort_index(); c = int(L.close[t]); k = np.arange(c - 3600, c - 540, 60); a = g[["bid", "ask"]].reindex(np.union1d(k, g.index)).ffill().reindex(k); a["ts"] = k; a["t"] = t; R.append(a)
    a = pd.concat(R, ignore_index=True).dropna(subset=["bid", "ask"]); a["m"] = L.close.reindex(a.t).to_numpy() - a.ts; a["m"] = a.m // 60; T = pd.to_datetime(a.ts, unit="s"); base = pd.to_datetime(L.pc.reindex(a.t).to_numpy(), unit="s"); at = lambda z, w: z.reindex(w).to_numpy()
    now = np.log(L.p.reindex(a.t).to_numpy()) + at(C, T) - at(C, base); a["P"] = norm.cdf((now - np.log(L.f.reindex(a.t).to_numpy())) / (at(S, T) * np.sqrt(np.maximum(a.m, 1)))); a["yes"] = (L.r.reindex(a.t) == "yes").to_numpy() * 1.; a["c"] = pd.to_datetime(L.close.reindex(a.t).to_numpy(), unit="s"); a["d"] = a.c.dt.normalize(); a["day"] = a.d; a["k"] = 60 - a.m; a["s"] = s; g = a.groupby("t")
    for n in (1, 5): a[f"bid{n}"], a[f"ask{n}"] = g.bid.shift(-n), g.ask.shift(-n)
    return a.dropna(subset=["P"])
from scipy.stats import norm
def table(n, A):
    two = A[(A.bid > 0) & (A.ask < 1)]; print(f"== {n}: strikes {A.t.nunique()} hours {A.c.nunique()} days {A.d.nunique()} spread {100 * (two.ask - two.bid).median():.0f}c log loss middle {loss((two.bid + two.ask) / 2, two.yes).mean():.4f} model {loss(two.P, two.yes).mean():.4f}")
    for ed in (.03, .05, .1):
        line(f"edge {ed}", bets(A, ed, p="P"), "s"); line("   one minute later", bets(A, ed, p="P", late=True)); line("   five minutes later", bets(A.assign(bid1=A.bid5, ask1=A.ask5), ed, p="P", late=True))
if __name__ == "__main__":
    a = {s: panel(s) for s in P if (D / f"data/hourly_{s}.parquet").exists()}; table("palladium and platinum (main)", pd.concat([a[s] for s in list(P)[:2]])); rest = [a[s] for s in list(P)[2:] if s in a]
    if rest: table("silver, gold, WTI", pd.concat(rest))
