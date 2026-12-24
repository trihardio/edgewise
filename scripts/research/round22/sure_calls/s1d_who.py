"""Is the printed chance true for this coin too, or only for the average coin? The touch chances of s1c split by how wild the name is, how wild the market is, and how young the name is."""
from s1c_touch import *


def split(name, C, H_, L_, ok, h, step, first, mkt):
    s = vols(np.log(C / C.shift(1)))["mid"] * np.sqrt(h)
    yr = C.index.year.to_numpy()
    idx = np.arange(0, len(C), step)
    lo, _ = extremes(C, H_, L_, h)
    z = (-lo.clip(upper=0) / s).where(ok).to_numpy("f4")[idx]
    m = np.isfinite(z)
    ii, z = np.repeat(idx, m.sum(1)), z[m]
    wild = s.where(ok).rank(axis=1, pct=True).to_numpy("f4")[idx][m]
    age = C.notna().cumsum().to_numpy("f4")[idx][m]
    mv = np.log(mkt / mkt.shift(1)).ewm(halflife=20).std()
    mw = mv.rolling(750, min_periods=250).rank(pct=True).to_numpy()[ii]
    R = []
    for y in range(first, 2027):
        past, te = z[ii + h < np.searchsorted(yr, y)], yr[ii] == y
        for g in (.01, .05, .20):
            d = np.quantile(past, 1 - g)
            R.append(pd.DataFrame(dict(said=int(100 * g), hit=z[te] >= d, name=np.digitize(wild[te], [1 / 3, 2 / 3]), market=np.where(np.isfinite(mw[te]), np.digitize(mw[te], [1 / 3, 2 / 3]), -1), young=age[te] < 250)))
    d = pd.concat(R)
    for by, lab in (("name", ("calm third", "middle", "wild third")), ("market", ("calm market", "middle", "wild market")), ("young", ("over a year", "young"))):
        t = 100 * d[d[by] >= 0].groupby([by, "said"]).hit.mean().unstack()
        print(name, h, "|", " | ".join(f"{lab[int(i)]}: " + " / ".join(f"{v:.1f}" for v in r) for i, r in t.iterrows()))


if __name__ == "__main__":
    print("chance said 1 / 5 / 20%, what happened:")
    z = {k: pd.read_parquet(RS / f"round22/picks_coins/data/daily_{k}.parquet") for k in ("close", "qv", "low", "high")}
    cols = [c for c in z["close"].columns if c.startswith("binance:")]
    for k in z:
        z[k] = z[k].reindex(columns=cols)
        z[k].index = z[k].index.tz_localize(None)
    ok = z["qv"].rolling(30, min_periods=20).mean().rank(axis=1, ascending=False) <= 100
    for h in (1, 7):
        split("coins", z["close"], z["high"], z["low"], ok, h, 2, 2022, z["close"]["binance:BTCUSDT"])
    del z
    d = pd.to_datetime(np.load(IDXD / "days.npy"))
    a = {k: pd.DataFrame(np.load(IDXD / f"{k}.npy").T, index=d).loc["2008":] for k in "CHLRV"}
    ok = ((a["R"] * a["V"]).rolling(20, min_periods=15).mean() >= 1e9) & a["C"].notna()
    x = pd.Series(np.load(IDXD / "X.npy"), d).loc["2008":].ffill()
    for h in (5, 20):
        split("IDX", a["C"].ffill(limit=60), a["H"], a["L"], ok, h, 3, 2013, x)
