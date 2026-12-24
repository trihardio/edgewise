"""Second round of attacks, all with netting: `last.py` = menus without the facts older rounds had already found, costs, coins, trades, luck; `last.py hour` = the same scores filled at the hour of env FWD."""
import sys, numpy as np, pandas as pd, pick as P
Z = np.load(P.D / "Z.npy"); w = P.w; B = range(16); avg = lambda z=Z, **k: pd.DataFrame({b: P.run(z[b], net=True, **k) for b in range(len(z))}).mean(axis=1)
s = lambda n, r: print(f"{n:34s}", {k: float(v) for k, v in P.st(r).items()}, flush=True)
if "hour" in sys.argv: s("fill hour " + sys.argv[-1], avg()); sys.exit()
b0 = pd.read_parquet(P.D / "books_net.parquet").mean(axis=1); s("base", b0)
gr = lambda r: [round(100 * float((v > 0).mean()), 1) for v in (r, r.resample("W").sum(), r.resample("ME").sum())] + [round(100 * float(v.min()), 1) for v in (r, r.resample("W").sum(), r.resample("ME").sum())]
print("green days weeks months, worst day week month", gr(b0), "NW t of the daily mean %.2f" % P.nw(b0.to_numpy(), 7), "without 2025", P.st(b0[b0.index.year != 2025])["cagr"], "| December", round(100 * float((1 + b0["2026-12"]).prod() - 1), 1))
x = pd.read_parquet(P.D / "shapes.parquet")["stop 0.98 target 0.95 n 10"]; print("2021 with facts chosen on July to December 2020 only (not in the claim):", P.st(x[x.index.year == 2021]))
s("1.5x costs", avg(mult=1.5)); s("3x costs", avg(mult=3.)); s("shorts only", avg(side="S")); s("longs only", avg(side="L"))
Zl = np.roll(Z, 1, axis=1); s("a day late", avg(Zl)); Zl = np.roll(Z, 3, axis=1); s("three days late", avg(Zl)); del Zl
T = pd.read_parquet(P.D / "trades.parquet"); T = T[P.days[T.i] >= "2021-12-31"]; g = T.groupby("sym").pnl.sum().sort_values(ascending=False)
dr = {i for i, c in enumerate(P.S) if c in set(g.index[:10])}; s("without the best 10 coins", avg(drop=dr)); dr |= {i for i, c in enumerate(P.S) if c in set(g.index[-10:])}; s("without the best and worst 10", avg(drop=dr))
meme = {i for i, c in enumerate(P.S) if P.cls.get(c) == "meme"}; s("no memecoins", avg(drop=meme)); c0 = P.cost.copy(); P.cost[list(meme)] = .0005 + .0028; s("memecoins at 28 bps slippage", avg()); P.cost[:] = c0
U0 = P.U.copy(); q = np.load(P.D / "panel.npz")["qv"]; med = pd.DataFrame(q).rolling(30, min_periods=20).median().to_numpy(); P.U &= med >= 1e7; s("coins over $10M a day only", avg()); P.U[:] = U0
m = med[T.i.to_numpy(), pd.Series(range(len(P.S)), P.S).reindex(T.sym).to_numpy()]; print("median daily volume of a traded coin, $M: 5th, 25th, 50th percentile", np.round(np.nanquantile(m, [.05, .25, .5]) / 1e6, 1), "| a trade is on average", round(100 * float(T.wt.mean()), 2), "% of the account, largest", round(100 * float(T.wt.max()), 2))
one = T.groupby(["i", "sym", "side"]).agg(pnl=("pnl", "sum"), ret=("ret", "first"), kind=("kind", "first"), n=("b", "size")).reset_index(); one["day"] = P.days[one.i].strftime("%Y-%m-%d"); one["pnl"] /= 16
print("coin-days", len(one), "biggest", one.nlargest(6, "pnl")[["day", "sym", "side", "ret", "pnl"]].round(3).to_numpy().tolist(), "worst", one.nsmallest(6, "pnl")[["day", "sym", "side", "ret", "pnl"]].round(3).to_numpy().tolist())
end = dict(zip(P.co.sym, P.co.a * 0 + P.co.h0 + P.co.n)); e = one.sym.map(end).to_numpy(); died = (one.i.to_numpy() + 1) * 24 + 4 + 168 > e; died &= e < (P.I1 - 20) * 24; print("trades whose coin stopped trading inside the week: n", int(died.sum()), "profit", round(float(one.pnl[died].sum()), 4), "of", round(float(one.pnl.sum()), 3))
wk = b0.resample("W").sum().sort_values(ascending=False); print("best 10 weeks give", round(100 * float(wk[:10].sum()), 1), "of", round(100 * float(wk.sum()), 1), "points")
rng = np.random.default_rng(11); four = (3, 5, 9, 14); Q = Z[list(four)]; s("books 3 5 9 14", avg(Q)); L = np.array([P.st(avg(Q[:, :, rng.permutation(Z.shape[2])]))["cagr"] for _ in range(30)]); print("30 twins, netted: mean %.1f best %.1f" % (L.mean(), L.max()))
# menus: what the yearly choice makes of the facts when the ones older rounds had found are taken off the list
DS0 = np.load(P.D / "ds.npy"); F0, R0, f0, n0 = P.F, P.RK, P.fam, P.names
for nm, out in (("menu without taker and buying/OI", ("taker", "buyoi")), ("menu without Flow Book's families", ("taker", "buyoi", "funding", "crowd", "oi")), ("only Flow Book's families", ("returns", "swings", "size"))):
    k = [i for i, f in enumerate(f0) if f not in out]; P.F, P.RK, P.fam, P.names = [F0[i] for i in k], np.asarray(R0[k]), f0[k], [n0[i] for i in k]; s(nm, avg(P.scores(DS0[k])))
