"""Resting orders on top of the gap. Post 15 minutes after the fill hour at that moment's price, filled only when a later 15-minute bar trades through it (5 bps, or 20 in the hard form; majors 1 and 4), maker fee 0.02%, no slippage; not filled in 4 hours: market order at that price then.
Everything against the price at the hour (round 21's windows, maker4.npz / maker4_hard.npz). what: all trades, only trades that cut a position, only trades that add."""
from d1_checks import *
R21 = ME.parents[1] / "round21/one_account/data"; SY = pd.read_csv(R21 / "syms.csv").s.tolist(); GRID = pd.date_range("2022-01-01", "2026-11-30 20:00", freq="4h")
def run(B, g, cb, cs, what):
    W, ret, net, al, sd = B["W"], B["ret"], B["net"], B["al"], B["side"]; T, N = W.shape; h = np.zeros(N); out, co = np.zeros(T), np.zeros(T)
    for t in range(T):
        w = W[t]; e = w - h; n = np.where(np.abs(e) > g[t], w - np.sign(e) * g[t], h); n = np.where((w == 0) | ~al[t], 0, n); d = n - h; cut = np.abs(n) < np.abs(h); ok = np.isfinite(cb[t]) & (True if what == "all" else cut if what == "cuts" else ~cut); u = np.where(ok, np.where(d > 0, cb[t], cs[t]), sd); c = (np.abs(d) * u).sum(); p = (n * net[t]).sum(); out[t] = p - c; co[t] = c; h = n * (1 + ret[t]) / (1 + p - c)
    s = B["d"] >= B["start"]; f = lambda x: pd.Series(x[s], B["d"][s])[:"2026-11-28"]; return f(out), f(co)
if __name__ == "__main__":
    rows = []
    for b in sys.argv[1].split(","):
        B0 = load(b); hr = 4 if b.startswith("lean") else 0; i = GRID.get_indexer(B0["d"] + pd.Timedelta(hours=hr)); j = np.array([SY.index(c) if c in SY else -1 for c in B0["cols"]]); s, _, m = parts(B0)
        for meme, sd in (("1%", B0["side"]), (".15%", np.minimum(B0["side"], .0015))):
            B = B0 | dict(side=sd); g = own(B, .05, size="now", sg=s, m=m); T0, C0 = run(B, g, np.full(g.shape, np.nan), np.full(g.shape, np.nan), "all"); L = acct(B, live(b, B))[0][:"2026-11-28"]
            for deep, f in (("5bp", "maker4"), ("20bp", "maker4_hard")):
                q = np.load(R21 / f"{f}.npz"); X = {k: np.where((i[:, None] >= 0) & (j[None] >= 0), q[k][np.maximum(i, 0)][:, np.maximum(j, 0)], np.nan).astype(float) for k in q.files}
                cb = np.where(X["fb"] == 1, X["post"] + 2e-4, X["end"] + sd); cs = np.where(X["fs"] == 1, -X["post"] + 2e-4, -X["end"] + sd); cb[~np.isfinite(X["fb"])] = np.nan; cs[~np.isfinite(X["fs"])] = np.nan
                for w in ("all", "cuts", "adds"): x, c = run(B, g, cb, cs, w); z = gain(x, T0); rows.append(dict(book=b, meme=meme, deep=deep, what=w, gap_paid=36500 * C0.mean(), rest_paid=36500 * c.mean(), gain=z[0], t=z[1], y=" ".join(f"{str(yy)[2:]}:{36500 * a.mean():+.1f}" for yy, a in (x * T0.std() / x.std() - T0).groupby(x.index.year))))
        print(pd.DataFrame(rows)[lambda q: q.book == b].drop(columns="book").round(2).to_string(index=False), flush=True)
    pd.DataFrame(rows).to_csv(ME / f"data/f1_{sys.argv[1].replace(',', '_')[:25]}.csv", index=False)
