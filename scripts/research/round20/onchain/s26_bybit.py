"""Bybit's coin balances: is the drain there real? Coins that trade only as perps on Binance (none of them used so far), liquidity, lags, size of the holding, halves of the coin list, and what the balance changes look like."""
import sys, numpy as np, pandas as pd, pyarrow.parquet as pq, warnings; warnings.filterwarnings("ignore")
from lib import st, yr, log, ex_best
from cexlib import load, universe, clean, Px, book, IDX, BAD
from coins import perp, T
S0 = "2023-03-01"; E = pd.Timestamp("2026-11-29"); nz = lambda x: x.where(x > 0); rows = []  # noqa: E731
def share(f, b, n): return -(f.rolling(n).sum() / nz(b.rolling(n).mean()))
have = {c.split(":")[1] for c in pq.ParquetFile(T / "p4_open.parquet").schema_arrow.names if c.startswith("binance:")}; o4 = pd.read_parquet(T / "p4_qv.parquet"); o4.index = o4.index.tz_localize(None).astype("datetime64[ns]")
for ex in (["bybit"], ["bitget"], ["okx"], ["bybit", "bitget"]):
    X = load(ex); us = set(universe(X)); syms = {c for q, _ in X.values() for c in q}; U2 = sorted(s + "USDT" for s in syms if s + "USDT" in have and s + "USDT" not in us and s not in BAD); f, b = clean(X, U2, floor=1e5); r, fu = perp(U2); r = r.reindex(IDX); fu = fu.reindex(IDX).fillna(0); px = pd.concat({c: q[1][c[:-4]] for c in U2 for q in [next(z for z in X.values() if c[:-4] in z[1])]}, axis=1); cols = [f"binance:{c}" for c in U2]; qv = o4[cols].set_axis(U2, axis=1); qv = qv.groupby(qv.index.normalize()).sum(min_count=1).reindex(IDX); liq = qv.rolling(30, min_periods=20).median().shift(1); live = r.notna() & (liq > 1e6) & (r.notna().rolling(60).sum().shift(1) >= 40)
    for n in (30, 60, 90):
        s = share(f, b, n).where(px > 2e5).shift(1).where(live); k = s.rank(axis=1, pct=True); m = s.notna().sum(axis=1); hi, lo = (k > 2 / 3) * 1., (k <= 1 / 3) * 1.; w = hi.div(hi.sum(axis=1), axis=0).fillna(0) - lo.div(lo.sum(axis=1), axis=0).fillna(0); w[m < 9] = 0; w = w.rolling(21).mean().fillna(0) / 2; z = ((w * (r.fillna(0).clip(-.95, 3) - fu)).sum(axis=1) - .0015 * w.diff().abs().sum(axis=1))[S0:E]; z = z[(w.abs().sum(axis=1) > 0).reindex(z.index).cummax()]
        if len(z) > 200: rows.append(dict(name=f"perp-only coins {'+'.join(ex)} {n}d", **st(z), note=yr(z))); print(f"FRESH coins (perp only) {'+'.join(ex):13s} {n}d, coins {len(U2)} usable {m[S0:].mean():.0f}", st(z), yr(z))
        elif n == 60: print(ex, "too few perp-only coins", len(U2), m.max())
X = load(["bybit"]); U = universe(X); P = Px(U); f, b = clean(X, U); usd = b * P.c.shift(1)
def ls(s, **k): a, c, w = book(s, P, **{"hold": 21, **k}); return ((a + c) / 2)[S0:]
G = share(f, b, 60)
for n, s, k in (("base", G.where(usd > 5e5), {}), ("lag 3 days", G.where(usd > 5e5), dict(lag=3)), ("lag 10 days", G.where(usd > 5e5), dict(lag=10)), ("2x cost", G.where(usd > 5e5), dict(cost=.004)), ("liquid $3M+", G.where(usd > 5e5), dict(u=P.live & (P.liq > 3e6))), ("liquid $10M+", G.where(usd > 5e5), dict(u=P.live & (P.liq > 1e7))), ("thin $1-3M", G.where(usd > 5e5), dict(u=P.live & (P.liq <= 3e6))), ("held over $3M", G.where(usd > 3e6), {}), ("10-day", share(f, b, 10).where(usd > 5e5), {}), ("180-day", share(f, b, 180).where(usd > 5e5), {}), ("perp shorts", G.where(usd > 5e5), dict(short="perp"))): z = ls(s, **k); rows.append(dict(name=f"bybit drain {n}", **st(z), note=yr(z))); print(f"  bybit {n:14s}", st(z), yr(z))
rng = np.random.default_rng(0); h = []
for i in range(30): a = rng.permutation(len(U))[: len(U) // 2]; m = pd.DataFrame(False, IDX, U); m.iloc[:, a] = True; h.append(st(ls(G.where((usd > 5e5) & m)))["sh"])
print("random halves of the coin list: Sharpe", np.round(np.quantile(h, [0, .1, .5, .9, 1]), 2)); w = book(G.where(usd > 5e5), P, hold=21)[2]; pnl = (w * P.r.fillna(0))[S0:].sum(); print("best coins", (pnl.nlargest(4) * 100).round(1).to_dict(), "worst", (pnl.nsmallest(3) * 100).round(1).to_dict(), "total %.0f%%" % (pnl.sum() * 100), "coins that paid %.0f%%" % ((pnl[pnl != 0] > 0).mean() * 100)); log("bybit drain checks", rows)
q = [np.nan]; base = G.where(usd > 5e5); q = [st(((lambda a, c: (a + c) / 2)(*book(pd.DataFrame(np.where(base.notna(), base.to_numpy()[:, rng.permutation(len(U))], np.nan), IDX, U), P, hold=21)[:2]))[S0:])["sh"] for _ in range(60)]; print("names shuffled: mean %.2f 95th %.2f max %.2f" % (np.nanmean(q), np.nanquantile(q, .95), np.nanmax(q)))
