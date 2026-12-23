"""Coins people look up while they break out: long only book on Binance perps with a Wikipedia article (alive at the time), 1x, decided at 00:00 UTC, traded at that open, taker cost, slippage, funding.
grid = 288 versions + rolling choice; luck N = every coin gets another coin's attention history (its own article-life mask moves with it)."""
from lib2 import *
from coin1 import feats, panelise, V, P, L, idx
S0 = "2020-09-01"; c = P.c; u = P.uni(250, 1e6); RAW = {k: x for k, x in panelise(feats(V)).items() if k in ("a3", "a28", "yoy")}; rk = lambda x: x.where(u).rank(axis=1, pct=True)
def ranks(R): W = {k: rk(x) for k, x in R.items()}; W["mix"] = (W["a3"] + W["a28"] + W["yoy"].fillna(.5)) / 3; return W
hi = {n: c >= c.rolling(n, min_periods=n).max() for n in (20, 50)}; btc = c["binance:BTCUSDT"]; bull = btc > btc.rolling(100).mean(); lr = np.log(c.where(c > 0)).diff(); sd = lr.rolling(30).std().shift(1); EV = {"new20": hi[20], "new50": hi[50], "bigup": lr > 2.5 * sd}
def book(M, H, rg, cap=.1, k=1.0, u=u):
    """each signal is held H days; equal weight, at most `cap` a coin, cash when few; rg = only while BTC is above its 100-day mean"""
    w = (M & u).astype(float).rolling(H, min_periods=1).max(); w = w.div(w.sum(axis=1).clip(lower=1 / cap), axis=0); w = w.mul(bull.astype(float), axis=0) if rg else w; return L.pnl(P, w, k=k)[S0:]
GRID = [(e, s, th, H, rg, cap) for e in EV for s in ("a3", "a28", "yoy", "mix") for th in (.5, .7) for H in (3, 7, 14) for rg in (0, 1) for cap in (.1, .2)]; nm = lambda g: f"{g[0]} {g[1]}>{g[2]} H{g[3]} reg{g[4]} cap{g[5]}"
def grid(W, G=GRID, k=1.0): return pd.DataFrame({nm(g): book(EV[g[0]] & (W[g[1]] > g[2]), g[3], g[4], g[5], k) for g in G})
def chain(M, n, crit=lambda p: p.mean() / p.std()): return pd.concat([M.loc[M.index.year == y, crit(M[M.index.year < y]).sort_values(ascending=False).index[:n]].mean(axis=1) for y in range(2022, 2027)])


if __name__ == "__main__":
    W = ranks(RAW); has = W["a3"].notna(); base = {}
    if sys.argv[1] == "grid":
        D = grid(W); D.to_parquet(ME / "out/coin6.parquet"); [log("coin_break_att2", k, D[k], 365) for k in D]; s = D.apply(lambda v: st(v, 365)["sr"]); p = s.index.str.split()
        for j, n in enumerate(("event", "attention", "hold", "regime", "cap")): print(n, s.groupby([q[j] for q in p]).median().round(2).to_dict())
        B = pd.DataFrame({f"{e} H{H} reg{rg} cap{cap}": book(EV[e] & has, H, rg, cap) for e in EV for H in (3, 7, 14) for rg in (0, 1) for cap in (.1, .2)}); show("all 288 averaged", D["2022":].mean(axis=1), 365); show("same books, any article", B["2022":].mean(axis=1), 365)
        A = pd.DataFrame({f"{e} H{H} reg{rg}": book(EV[e], H, rg) for e in EV for H in (3, 7, 14) for rg in (0, 1)}); show("same books, all coins", A["2022":].mean(axis=1), 365)
        for n in (1, 5, 20): show(f"rolling best {n}", chain(D, n), 365, "coin_break_roll"); show("   any article", chain(B, min(n, 10)), 365)
        x = chain(D, 5); x.rename("ret").rename_axis("date").to_csv(ME / "out/coin_roll5.csv"); print({y: D[D.index.year < y].apply(lambda v: v.mean() / v.std()).idxmax() for y in range(2022, 2027)})
        show("rolling 5 at double cost", chain(grid(W, k=2.0), 5), 365); f = P.net["binance:BTCUSDT"]; show("BTC", f["2022":], 365); pd.DataFrame(B).to_parquet(ME / "out/coin6_base.parquet")
    else:
        rng = np.random.default_rng(int(sys.argv[2])); art = np.flatnonzero(RAW["a3"].notna().any().to_numpy()); G = [g for g in GRID if g[2] == .7 and g[5] == .1]; rows = []; real = grid(W, G); f = lambda M: dict(mean=st(M["2022":].mean(axis=1), 365)["sr"], mean_all=st(M.mean(axis=1), 365)["sr"], roll=st(chain(M, 5), 365)["sr"]); print("real", f(real), flush=True)
        for i in range(int(sys.argv[3])):
            q = np.arange(len(P.cols)); q[art] = rng.permutation(art); Q = {k: pd.DataFrame(x.to_numpy()[:, q], x.index, x.columns).where(RAW["a3"].notna()) for k, x in RAW.items()}; rows.append(f(grid(ranks(Q), G))); pd.DataFrame(rows).to_csv(ME / f"out/coin6_luck_{sys.argv[2]}.csv", index=False)
        print(pd.DataFrame(rows).describe().round(2).to_string())
