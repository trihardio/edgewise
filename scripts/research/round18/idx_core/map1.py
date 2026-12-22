"""R by state at the signal, terciles cut on odd quarters. Design only."""
from lib18 import *
m, f, P = setup(); U = m["liq"] | m["mid"]; RR = rules(m, P, U); idx = P["idx"]; a, b = idx.searchsorted(pd.Timestamp("2005-01-01")), len(idx)
X = m["X"]; br = m["br50"]; xr = X.pct_change(); ec = pd.read_csv(W1 / "cache/ecb.csv", index_col=0, parse_dates=True).usdidr.shift(1).reindex(idx, method="ffill")
nh = ((m["C"] >= m["Cf"].rolling(250, min_periods=250).max()) & U).sum(axis=1) / U.sum(axis=1).clip(lower=1)
day = pd.DataFrame({"br50": br, "dbr10": br - br.shift(10), "x200": X / X.rolling(200).mean() - 1, "xm20": X / X.shift(20) - 1, "xm63": X / X.shift(63) - 1, "xvol20": xr.rolling(20).std(), "xdd": X / X.rolling(250).max() - 1,
    "idr20": ec / ec.shift(20) - 1, "newhi": nh, "nU": U.sum(axis=1)}, idx)
bull = m["bull"].astype(int); day["bullage"] = bull.groupby((bull == 0).cumsum()).cumsum()
st = {n: f[n].to_numpy(float) for n in ("val20", "mom252", "mom63", "mom21", "vol60", "volshock", "vshock1", "beta", "smooth", "resmom", "illiq", "max21", "dy", "fip")}
allT = []
for n, R in RR.items():
    T = trades(P, R, a, b); T["rule"] = n; T["atrp"] = T["at"] / T.raw; T["d"] = idx[T.e.to_numpy()]
    for c in day: T[c] = day[c].to_numpy()[T.s]
    for c, v in st.items(): T[c] = v[T.s, T.j]
    T["liq5"] = m["liq"].to_numpy()[T.s, T.j]; allT.append(T); o = odd(T.d)
    q = T.groupby(T.d.dt.year).r.agg(["size", "mean"]).round(2); print(n, len(T), "R odd/even", T.r[o].mean().round(2), T.r[~o].mean().round(2), "win", (T.r > 0).mean().round(3), "ret", T.ret.mean().round(4), "2x", trades(P, R, a, b, k=2).r.mean().round(2)); print(" ", " ".join(f"{y}:{int(s)}/{x}" for y, s, x in q.itertuples()))
T = pd.concat(allT); T.to_parquet("cache/design_trades.parquet"); o = odd(T.d); rows = []
for c in list(day) + list(st) + ["atrp"]:
    cu = np.nanquantile(T[c][o], [1 / 3, 2 / 3]); g = np.digitize(T[c], cu); g = np.where(T[c].isna(), 9, g); r = [c]
    for n in RR:
        k = (T.rule == n).to_numpy()
        for h in (o, ~o): r += [T.r[k & h & (g == 2)].mean() - T.r[k & h & (g == 0)].mean()]
    ic = [T[k & h][[c, "r"]].corr("spearman").iloc[0, 1] for k in [np.ones(len(T), bool)] for h in (o, ~o)]; rows.append(r + ic)
D = pd.DataFrame(rows, columns="state v10_o v10_e alt_o alt_e calm_o calm_e ic_o ic_e".split()).round(2); D.to_csv("out/map1.csv", index=False); print(D.to_string(index=False))
