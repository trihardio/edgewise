"""State petrol: chance of each bucket from the changes already printed, against the quotes. state2.py DESIGN|READ"""
from lib import *
MODE = sys.argv[1]; CUT = pd.Timestamp("2026-11-30"); E_ = np.array([-99, -1.5, -.5, .5, 1.5, 99]); BK = ["LD", "SD", "MC", "SI", "LI"]
L = pd.read_parquet(D / "data/wide/list_state.parquet"); L["st"] = L.s.str[-2:]; L["d"] = pd.to_datetime(L.e.str.split("-").str[1], format="%y%b%d"); L["x"] = pd.to_numeric(L.x, errors="coerce"); L["b"] = L.t.str.split("-").str[-1]
if MODE == "DESIGN": L = L[L.d <= CUT]
C = L.groupby(["d", "st"]).x.first().unstack(); C = C.reindex(pd.date_range(C.index[0], C.index[-1])); m = C.mean(axis=1)
def table(first=6):
    """For each day and state: mean, sd of tomorrow's change and the chance of each bucket, from the days before only."""
    A = C.clip(-6, 6); mm = A.mean(axis=1); X = {"l1": A.shift(1), "l2": A.shift(2), "l7": A.shift(7).where(A.shift(7).notna(), A.shift(1)), "n1": A.shift(1) * 0 + mm.shift(1).to_numpy()[:, None], "mu": A.shift(1).expanding(3).mean()}; Z = pd.concat({k: v.stack() for k, v in X.items()}, axis=1).dropna(); y = A.stack().reindex(Z.index); out = []
    for d in C.index[first:]:
        tr = Z.index.get_level_values(0) < d; tr &= y.notna().to_numpy(); te = Z.index.get_level_values(0) == d
        if tr.sum() < 100 or not te.any(): continue
        W = np.c_[np.ones(tr.sum()), Z[tr].to_numpy()]; w = np.linalg.solve(W.T @ W + 3 * np.eye(6), W.T @ y[tr].to_numpy()); r = y[tr] - W @ w; s0 = (r ** 2).mean(); n = r.groupby(level=1).size(); s = np.sqrt(((r ** 2).groupby(level=1).sum() + 6 * s0) / (n + 6)); u = np.sort((r / s.reindex(r.index.get_level_values(1)).to_numpy()).to_numpy())
        T = Z[te]; mu = np.c_[np.ones(len(T)), T.to_numpy()] @ w; sd = s.reindex(T.index.get_level_values(1)).fillna(s0 ** .5).to_numpy(); cdf = np.searchsorted(u, ((E_[None, :] - 1e-9 - mu[:, None]) / sd[:, None])) / len(u); p = (np.diff(cdf, axis=1) + .004) / 1.02; f = pd.DataFrame(p, columns=BK); f["st"] = T.index.get_level_values(1); f["d"] = d; f["mu"], f["sd"] = mu, sd; out.append(f)
    return pd.concat(out)
P = table(); k = P.melt(["st", "d", "mu", "sd"], BK, "b", "P"); q = pd.read_parquet(D / "data/wide/q_state.parquet").drop_duplicates(["t", "ts"]).merge(L[["t", "e", "st", "d", "b", "r", "open"]], on="t").merge(k, on=["st", "d", "b"]); q["yes"] = (q.r == "yes") * 1.; q["k"] = ((q.ts - q.open) / 3600).round().astype(int); q = q[q.k.between(1, 15)].sort_values(["t", "ts"])
if MODE == "READ": q = q[q.d > CUT]  # ALL keeps every day
g = q.groupby("t"); q["bid1"], q["ask1"] = g.bid.shift(-1), g.ask.shift(-1); q["c"] = q.d; q["mid"] = (q.bid + q.ask) / 2
if __name__ == "__main__":
    print(MODE, "rows", len(q), "events", q.e.nunique(), "days", q.d.nunique(), q.d.min().date(), q.d.max().date()); two = q[(q.bid > 0) & (q.ask < 1)]
    print("hour: spread median, log loss middle / model:", {h: (round(100 * (z.ask - z.bid).median()), round(loss(z.mid, z.yes).mean(), 3), round(loss(z.P, z.yes).mean(), 3)) for h, z in two.groupby("k") if h in (1, 2, 4, 8, 12, 15)}); z = two[two.k.between(2, 15)]; e = z.groupby(["e", "k"]).agg(a=("ask", "sum"), b=("bid", "sum"), n=("t", "size")); e = e[e.n == 5]; print("all five asks add to", round(e.a.mean(), 2), "bids", round(e.b.mean(), 2), "sure gains", int((e.a < .95).sum()), int((e.b > 1.05).sum()), "of", len(e))
    for hs in ((1, 4), (5, 15), (1, 15)):
        for ed in (.03, .06, .1): z = q[q.k.between(*hs)]; line(f"hours {hs} edge {ed}", bets(z, ed, p="P")); line("   an hour later", bets(z, ed, p="P", late=True)); line("   2c worse", bets(z, ed, slip=.02, p="P"))
    b = bets(q, .06, p="P"); line("by side", b, "side"); line("by bucket", b, "b")
    pb = pd.cut(two.mid, [0, .05, .1, .2, .4, .6, .8, .9, 1]); print("yes minus middle by price, c:", (100 * (two.yes - two.mid)).groupby(pb, observed=True).mean().round(1).tolist())
