"""Second reviewer's extra tests on the rebuilt book. python extra.py"""
from run2 import *
D = load(); d = D["days"]; net = np.load(ME / "data/net_lab.npy"); y = d.year.to_numpy(); b0 = d.searchsorted(pd.Timestamp("2011-01-01")); z = np.load(ME / "data/panel.npz"); src = D["src"]

# 1. Yahoo's opens carry 2020-24 (the exchange file has none). Where both exist, do they agree?
Y = pd.read_parquet(ME.parents[1] / "round14/w1_idx_bear/cache/panel.parquet", columns=["day", "sym", "open", "close"], filters=[("day", ">=", pd.Timestamp("2025-01-01"))]); Y["code"] = Y.sym.str[4:]; Y = Y[Y.close > 0]
nm = list(D["names"]); i = d.get_indexer(pd.DatetimeIndex(Y.day)); j = np.array([nm.index(c) if c in nm else -1 for c in Y.code]); k = (i >= 0) & (j >= 0); i, j, yo = i[k], j[k], (Y.open / Y.close).to_numpy()[k]
m = (src[i, j] == 2) & D["pool"][i, j]; mine = (D["O"] / D["C"])[i, j]; e = (yo / mine - 1)[m]; print("Yahoo open against exchange open, tradable names 2025 on:", m.sum(), "stock-days, equal to 0.1%:", round(100 * np.mean(abs(e) < 1e-3), 1), "% mean gap bp", round(1e4 * np.nanmean(np.clip(e, -.2, .2)), 1), "last Yahoo day", str(Y.day.max())[:10])

B = Book(D, net); B.weights(); W = B.target(); q = B.run(W); show("rebuilt book", q, d); r = pd.Series(q["ret"], d)["2011":]; WL, WN = B.WL.copy(), B.WN.copy()
# 2. halves: survivors-only prices against every listed stock
for n, x in (("2011-2019, survivors only", r[:"2019"]), ("2020-2026, every listed stock", r["2020":])): s = stat(x.to_numpy(), x.index, x.index[0].year); print(n, {k: s[k] for k in ("cagr", "sharpe", "dd", "ex1", "ex2")})
# 3. harsher fills
B2 = Book({**D, "nobuy": D["nobuy"] | (src == 4)}, net); B2.weights(); show("no buy where the open is a stand-in", B2.run(B2.target()), d)
vw = load("vw")["O"]; hi, lo = np.fmax(D["O"], vw), np.fmin(D["O"], vw)
half = np.nanmean(np.where(D["pool"], (hi - lo) / 2 / D["O"], np.nan)); print("mean half gap between open and day average, tradable names", round(100 * half, 2), "%"); show("that half gap paid on every trade, both sides", B.run(W, slip=float(half)), d)
# 4. is the join worth it? same nets, same engine, block draws of 40 sessions
L_, N_ = (pd.Series(B.run(B.target(a=a))["ret"], d)["2011":] for a in (1., 0.)); g = np.random.default_rng(3); n = len(r); I = (g.integers(0, n - 40, (3000, n // 40 + 1))[:, :, None] + np.arange(40)).reshape(3000, -1)[:, :n]
def sm(x): e = np.cumprod(1 + x.to_numpy()[I], 1); return e[:, -1] ** (243 / n) - 1, 1 - (e / np.maximum.accumulate(np.maximum(e, 1), 1)).min(1), x.to_numpy()[I].mean(1) / x.to_numpy()[I].std(1) * 243 ** .5
c0, f0, s0 = sm(r); print("block draws of the book: worst fall median, 95th", (100 * np.percentile(f0, [50, 95])).round(1), "a year 5th, 50th", (100 * np.percentile(c0, [5, 50])).round(1))
for nn, x in (("Leaders voters", L_), ("neural voters", N_)): c1, f1, s1 = sm(x); print(nn, "corr", round(r.corr(x), 2), "| share of draws in which the join has: higher return", round(100 * np.mean(c0 > c1)), "smaller fall", round(100 * np.mean(f0 < f1)), "more return per fall", round(100 * np.mean(c0 / f0 > c1 / f1)), "higher Sharpe", round(100 * np.mean(s0 > s1)))
# 5. scale: independent days, trades
H = q["H"]; new = (H[b0:] > .002) & ~(H[b0 - 1:-1] > .002); print("new positions", int(new.sum()), "on", int(new.any(1).sum()), "days; names held", round(float((H[b0:] > .002).sum(1).mean()), 1), "biggest holding", round(float(H[b0:].max()), 3)); print("last close", d[-1].date(), "breadth", round(float(D["br"][-1]), 2), "invested", round(float(q["inv"][-1]), 2), "held", {nm[j]: round(100 * float(H[-1, j]), 1) for j in np.argsort(-H[-1])[:10] if H[-1, j] > 0})
