"""Winner picker: trees estimate each coin's chance of a big gain in the next 14 days (facts, raw levels, market state). Buy the best N,
short an equal amount of the market. Scores saved to data/pick.parquet; three seeds averaged."""
from opt import *
P = Panel(); W = pd.read_parquet(ME / "data/wide.parquet")
rk = [c for c in W if c not in META and c[:2] not in ("L_", "M_") and c != "up14" and c not in POS]; lv = [c for c in W if c[:2] in ("L_", "M_") and c[2:] not in POS]
SB = dict(learning_rate=.01, num_leaves=8, feature_fraction=.1, min_data_in_leaf=3000); idx = P.idx
if __name__ == "__main__":
    out = W[["d", "s", "rank"]].copy(); imp = []
    for nm, lo, hi in (("big", 0, 100), ("small", 100, 300), ("all", 0, 300)):
        q = ((W["rank"] > lo) & (W["rank"] <= hi)).to_numpy(); L = W[q]; X = L[rk + lv].to_numpy(np.float32); d = L.d.to_numpy().astype(int); ok = (L.y14.notna() & L.up14.notna()).to_numpy()
        Y = {"up30": L.y14 > .3, "up100": L.up14 > 1., "mean": L.y14.clip(-.6, 1.5), "dn30": L.y14 < -.3}
        V = {k: np.full(len(L), np.nan, np.float32) for k in Y}
        for t0 in pd.date_range("2021-07-01", idx[-1].tz_localize(None), freq="3MS", tz="UTC"):
            i, j = idx.searchsorted(t0), min(idx.searchsorted(t0 + pd.DateOffset(months=3)), len(idx)); tr, te = (d <= i - 18) & ok, (d >= i - 1) & (d < (j - 1 if j < len(idx) else j))
            for k, y in Y.items():
                D = lgb.Dataset(X[tr], y.to_numpy()[tr].astype(float)); s = 0
                for sd in range(3):
                    m = lgb.train({**LGB, **SB, "objective": "regression" if k == "mean" else "binary", "seed": sd}, D, 200); s = s + m.predict(X[te], num_threads=2) / 3
                if k == "up30": imp.append(pd.Series(m.feature_importance("gain"), rk + lv) / m.feature_importance("gain").sum())
                V[k][te] = s
        for k in V: out.loc[q, f"{nm}_{k}"] = V[k]
        print(nm, pd.concat(imp, axis=1).mean(axis=1).sort_values(ascending=False).head(10).round(3).to_dict(), flush=True); imp = []
    out.to_parquet(ME / "data/pick.parquet")
