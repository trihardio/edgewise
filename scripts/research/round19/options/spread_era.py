"""Two checks of engine T on raw trades. (1) Leg price used vs the VWAP actually traded in the same strike 08:00-14:00.
(2) How much wider prices scattered inside one hour in earlier years: median (high-low)/VWAP of hours with 2+ trades, vs 2024-26."""
from teng import *
SG = pd.read_pickle(H / "data/signals.pkl"); O = []; E = []
for c in ("BTC", "ETH"):
    C = coin(c); A = tp(c); px = pd.read_parquet(H / f"data/perp_{c}.parquet").iloc[:, 0]
    for i in [i for i, t in enumerate(C.ix) if t.dayofweek == 4]:
        for nm, T, tol in (("STD", 28, 7), ("STD", 7, 0), ("P25", 14, 0)):
            n = pick(c, i, T, tol)
            if n is None: continue
            z = tpath(c, i, n, STR[nm], info=True)
            if z is None: continue
            f = H / f"data/tape/{c}_{(C.ix[i] + pd.Timedelta(days=n)).date()}.parquet"; d = pd.read_parquet(f); t0 = int(C.ix[i].timestamp() * 1000); d = d[(d.ticks >= t0) & (d.ticks < t0 + 6 * 3600000)]
            for (cl, _, _), K in zip(STR[nm], z[1]["K"]):
                g = d[d.name.str.endswith(f"-{K:g}-{'C' if cl else 'P'}")]
                if not len(g): O.append((c, nm, T, C.ix[i].year, np.nan)); continue
                t = pd.to_datetime(g.ticks, unit="ms", utc=True); S = (px.reindex(t).to_numpy() + px.reindex(t + pd.Timedelta(hours=1)).to_numpy()) / 2
                m = np.array([val(A.e[(i, i + n)], np.array([K]), np.array([cl]), s, n - (u - C.ix[i]).total_seconds() / 86400 - .02, C)[0][0] for s, u in zip(S, t)]); O.append((c, nm, T, C.ix[i].year, float((g.cost / g.volume * S / m) @ g.volume / g.volume.sum())))
O = pd.DataFrame(O, columns="c k T y r".split()); print("share of legs whose exact strike traded", O.groupby(["c", "k", "T"]).r.apply(lambda x: x.notna().mean()).round(2).to_dict()); print("traded / model: median, mean"); print(O.groupby(["c", "k", "T"]).r.agg(["median", "mean", "std"]).round(3).to_string()); print(O.groupby("y").r.median().round(3).to_dict())
for c in ("BTC", "ETH"):
    for f in sorted((H / "data/tape").glob(f"{c}_*.parquet"))[::4]:
        d = pd.read_parquet(f); d = d[(d.high > d.low) & (d.close > .005)]; E.append((c, int(f.stem[4:8]), ((d.high - d.low) / d.close).median()))
E = pd.DataFrame(E, columns="c y x".split()).groupby(["c", "y"]).x.median().unstack(); print((E.div(E[[2024, 2025, 2026]].mean(axis=1), axis=0)).round(2).to_string())
