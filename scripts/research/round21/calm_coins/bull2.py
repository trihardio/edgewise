"""Calm in Bulls: rolling yearly choice, luck, alpha, sameness file, fresh coins, other hedges."""
from bull import *
from chain import chain

g = lambda z: z.mean() / z.std() * 365**.5  # noqa: E731
G = pd.concat([pd.read_parquet(HERE / f"data/bull_{s}.parquet") for s in ("vol90", "vol180", "idi90")], axis=1)
O = pd.concat([pd.read_parquet(HERE / f"data/gated_{s}.parquet") for s in ("vol30", "vol90", "vol180")], axis=1)
G, O = G[G.index >= "2020-07-01"], O[O.index >= "2020-07-01"]
z = g(G[G.index >= "2022"])
print(G.shape[1], "versions, above zero 2022-26", ((1 + G[G.index >= "2022"]).prod() > 1).sum(), "median sharpe", round(z.median(), 2))
for i, nm in enumerate(("sig", "q", "average", "stop", "exit")):
    print("  ", nm, z.groupby([c.split("|")[i] for c in G]).mean().round(2).to_dict())
al = pd.concat([G, O.add_prefix("gate|")], axis=1)
for tag, X in (("bull family", G), ("bull family and all gates, on or off", al)):
    for n in (1, 5, 10):
        x, pk = chain(X, n)
        line(f"{tag} best {n}", x, "bull3", start="2022-01-01")
        if tag == "bull family" and n == 5:
            C = x
    print("   ", pk)
line("average of the family", G.mean(axis=1), start="2022-01-01")
C.rename("ret").rename_axis("date").to_csv(HERE / "data/calm_in_bulls.csv")
y = (1 + C).groupby(C.index.year).prod(); e = C[C.index.year != y.idxmax()]; line("chain without its best year", e, start="2022-01-01")
P = perps()
U = P.uni(100)
M = np.vstack([U[:1] * 0., norm(U.astype(float))[:-1]])
B = np.zeros_like(P.c); B[:, P.btc] = 1
big = np.zeros_like(P.c); big[:, [P.cols.index(c) for c in ("BTCUSDT", "ETHUSDT")]] = .5
mk = pd.DataFrame({"btc": P.ret[:, P.btc], "alt": np.nansum(M * np.nan_to_num(P.ret), 1)}, P.idx)
W, on = weights(P, "vol180", .2, 200)
mk["btc_bull"], mk["alt_bull"] = mk.btc * on, mk.alt * on
A = np.column_stack([np.ones(len(C)), mk.loc[C.index]]); b, *_ = np.linalg.lstsq(A, C, rcond=None); r = C - A @ b
print("chain alpha", round(b[0] * 36500, 1), "t", round(b[0] / np.sqrt(r @ r / (len(C) - 5) * np.linalg.inv(A.T @ A)[0, 0]), 2), "betas", b[1:].round(2), "days in", int((C != 0).sum()), "spells of bull", int((np.diff(on[P.idx >= "2022-01-01"].astype(int)) == 1).sum()))
print("quarters positive", f"{((1 + C).resample('QE').prod() > 1).mean():.0%}", "months in", int(((1 + C).resample('ME').prod() != 1).sum()))
L, K = legs(P, P.sig("vol180"), U)
o = on[:, None]
for nm, w in (("calm long, short market", L - M), ("calm long, short BTC", L - B), ("BTC and ETH long, short wild", big - K), ("market long, short wild", M - K), ("BTC and ETH long, short market", big - M),
              ("calm without BTC and ETH long, short wild", norm(np.where(big > 0, 0, L)) - K), ("market long alone", 2 * M), ("calm long alone", 2 * L)):
    line(f"in bull: {nm}", run(P, .5 * w * o, off=~on), "bull3")
x, tu, by = run(P, W * o, off=~on, parts=True)
c = pd.Series(by[P.idx >= "2020-07-01"].sum(0), P.cols).sort_values(); print("worst", (c.head(6) * 100).round().astype(int).to_dict(), "best", (c.tail(8) * 100).round().astype(int).to_dict(), "sum", round(c.sum() * 100), "turnover a year", round(tu.mean() * 365, 1))
b = pd.read_parquet(ROOT / "data/cache/binance_vision/spot_1d/BTCUSDT.parquet").close.astype(float)
b.index = b.index.normalize()
ab = (b > b.rolling(200, min_periods=100).mean())
for nm, X, mq, a in (("Bybit only", bybit_only(), 5e5, "2023-01-01"), ("BTC pairs", btcspot(), 1e5, "2018-01-01")):
    G1 = np.r_[False, ab.reindex(X.idx).ffill().fillna(False).to_numpy(bool)[:-1]]
    U = X.uni(100, mq); U[:, X.btc] = False
    for s in ("vol90", "vol180"):
        L, K = legs(X, X.sig(s), U, .2, minn=15)
        for st in (0, .5):
            line(f"{nm} {s} bull stop{st} (bull {G1.mean():.0%})", run(X, .5 * (L - K) * G1[:, None], stop=st, off=~G1), "bull3", start=a)
