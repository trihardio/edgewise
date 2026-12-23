"""What idle rupiah can earn, by session, known the day before: bills (interbank rate less 20% tax, published a month late), dollars (ECB cross rate), gold in
rupiah (New York close, one day late). Files are round 19's (idx52w/data)."""
from lib import *
P19 = ME.parents[2] / "round19/idx52w/data"
def parked():
    fx = pd.read_csv(P19 / "ecb.csv", usecols=["CURRENCY", "TIME_PERIOD", "OBS_VALUE"]).pivot(index="TIME_PERIOD", columns="CURRENCY", values="OBS_VALUE"); fx.index = pd.to_datetime(fx.index).astype("datetime64[ns]"); usd = (fx.IDR / fx.USD).dropna()
    g = pd.read_csv(P19 / "gold.csv", index_col=0, parse_dates=True).close; g.index = g.index.astype("datetime64[ns]"); idx = IDX.astype("datetime64[ns]")
    al = lambda s: s.reindex(s.index.union(idx)).ffill().shift(1).reindex(idx); U, G = al(usd), al(g) * al(usd)
    y = pd.read_csv(P19 / "IRSTCI01IDM156N.csv", index_col=0, parse_dates=True).iloc[:, 0]; y.index = y.index.astype("datetime64[ns]") + pd.Timedelta(days=32); rp = (y.reindex(y.index.union(idx)).ffill().reindex(idx).fillna(5) / 100 * .8 / 243)
    return dict(rp=rp.to_numpy(float), usd=U.pct_change().fillna(0).to_numpy(float), gold=G.pct_change().fillna(0).to_numpy(float), usdl=U.to_numpy(float), goldl=G.to_numpy(float))
if __name__ == "__main__":
    q = parked(); d = pd.DataFrame({k: q[k] for k in ("rp", "usd", "gold")}, IDX); print((100 * ((1 + d).groupby(d.index.year).prod() - 1)).round(1).T.to_string()); print("biggest days", d.abs().max().round(3).to_dict(), "flat days", (d == 0).mean().round(3).to_dict(), "last level usd, gold", q["usdl"][-1], q["goldl"][-1])
