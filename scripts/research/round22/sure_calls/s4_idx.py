"""Statement 4: IDX stocks that should not be held. 'Will do worse than the IHSG over h sessions', 'a buyer tomorrow loses after costs', 'will trade 10% lower at some point'.
And the other way round, 'a buyer tomorrow makes money after costs'. Repaired table (dead names in); a stock that stops trading keeps its last price (sensitivity: half).
Saved = IHSG return minus what a buyer of the stock got after costs. No shorting on IDX: following the call means not owning the stock."""
from core import *

D = RS / "round22/picks_idx/data"


def tick(p):
    return np.select([p < 200, p < 500, p < 2000, p < 5000], [1, 2, 5, 10], 25)


if __name__ == "__main__":
    d = pd.to_datetime(np.load(D / "days.npy"))
    k = d >= "2007-01-01"
    d = d[k]
    A = {x: pd.DataFrame(np.load(D / f"{x}.npy", mmap_mode="r")[:, k].T.astype("f4"), index=d) for x in "OCHLRV"}
    ix = pd.Series(np.load(D / "X.npy")[k], d).ffill()
    C = A["C"].ffill(limit=1500)
    traded = A["C"].notna() & (A["V"] > 0)
    val = (A["R"] * A["V"]).fillna(0)
    v20 = val.rolling(20, min_periods=15).mean()
    lr = np.log(C / C.shift(1))
    hi250, lo250 = C.rolling(250, min_periods=60).max(), C.rolling(250, min_periods=60).min()
    age = traded.cumsum()
    ma50 = C.rolling(50, min_periods=50).mean()
    br = ((C > ma50) & traded).sum(axis=1) / (ma50.notna() & traded).sum(axis=1).clip(lower=1)
    f = {"r5": C / C.shift(5) - 1, "r20": C / C.shift(20) - 1, "r60": C / C.shift(60) - 1, "r120": C / C.shift(120) - 1, "r250": C / C.shift(250) - 1, "high": C / hi250 - 1, "low": C / lo250 - 1, "v20": lr.rolling(20).std(), "v60": lr.rolling(60, min_periods=40).std(),
         "v250": lr.rolling(250, min_periods=60).std(), "best20": lr.rolling(20).max(), "worst20": lr.rolling(20).min(), "ups60": (lr > .09).rolling(60).sum(), "liq": np.log10(v20.clip(lower=1)), "liqchg": np.log(v20 / val.rolling(120, min_periods=60).mean().clip(lower=1)),
         "zero60": 1 - traded.rolling(60).mean(), "age": age.clip(upper=1500), "range20": np.log(A["H"] / A["L"]).rolling(20, min_periods=10).mean()}
    fn = [pd.read_parquet(D / f"f_{x}.parquet") for x in ("net", "value")]
    names = np.load(D / "names.npy")
    fn = [x.reindex(columns=names).reindex(d).set_axis(range(len(names)), axis=1) for x in fn]
    f["for20"] = fn[0].rolling(20, min_periods=10).sum() / fn[1].rolling(20, min_periods=10).sum()
    f["for60"] = fn[0].rolling(60, min_periods=30).sum() / fn[1].rolling(60, min_periods=30).sum()
    g = {"ix60": ix / ix.shift(60) - 1, "ix200": ix / ix.rolling(200).mean() - 1, "ixv": np.log(ix / ix.shift(1)).rolling(20).std(), "breadth": br}
    ok = (traded & (v20 >= 1e9) & (age >= 60) & (A["R"] >= 51)).to_numpy().copy()
    ok[np.arange(len(d)) % 5 != 0] = False
    O = A["O"].where(A["O"] > 0).to_numpy()
    Cn = C.to_numpy()
    Lo = A["L"].to_numpy()
    Rn = A["R"].to_numpy()
    Tn = traded.to_numpy()
    xn = ix.to_numpy()
    n = len(d)
    R, imps = [], {}
    for h in (20, 60, 120, 250):
        ti, ci = np.nonzero(ok)
        m = ti + 1 + h < n
        ti, ci = ti[m], ci[m]
        buy = O[ti + 1, ci]
        m = np.isfinite(buy) & Tn[ti + 1, ci]
        ti, ci, buy = ti[m], ci[m], buy[m]
        half = tick(Rn[ti, ci]) / Rn[ti, ci]                        # one tick a side, at the quoted price of that evening
        sell = np.where(np.isfinite(O[ti + 1 + h, ci]) & Tn[ti + 1 + h, ci], O[ti + 1 + h, ci], Cn[ti + 1 + h, ci])
        gross = sell / buy
        net = gross * (1 - .0025 - half) / (1 + .0015 + half) - 1
        ixr = xn[ti + 1 + h] / xn[ti] - 1
        low_ = np.full(len(ti), np.inf, "f4")
        for u in range(1, h + 1):
            low_ = np.fmin(low_, Lo[ti + u, ci])
        stuck = ~Tn[np.minimum(ti + 1 + h, n - 1), ci] & (Cn[ti + 1 + h, ci] == Cn[np.maximum(ti + 1 + h - 20, 0), ci])
        X = np.column_stack([v.to_numpy()[ti, ci] for v in f.values()] + [v.to_numpy()[ti] for v in g.values()]).astype("f4")
        t = d[ti]
        end = d[ti + 1 + h]
        for nm, y in (("worse than IHSG", net < ixr), ("buyer loses", net < 0), ("trades 10% lower", low_ < .9 * buy), ("buyer wins", net > 0)):
            p, imp = walk(X, y.astype(int), t, end, 2012, seeds=1)
            z = pd.DataFrame(dict(t=t, end=end, p=p, hit=y.astype(float), net=np.where(nm == "buyer wins", net, ixr - net), s=names[ci], block=ti // h, buyer=net, ihsg=ixr, stuck=stuck)).dropna(subset=["p"])
            z.to_parquet(DATA / f"s4_{nm.replace(' ', '_').replace('%', '')}_{h}.parquet")
            R += curve(z, 2014, name=f"{nm}, {h}")[0]
            imps[nm, h] = pd.Series(imp, [*f, *g]).sort_values(ascending=False).index[:7].tolist()
        print(h, len(ti), "rows, stuck at the end %.1f%%" % (100 * stuck.mean()), imps["worse than IHSG", h], flush=True)
    table(R)
    pd.DataFrame(R).to_csv(DATA / "s4.csv", index=False)
