"""Spot/perp drift around option expiry (Friday 08:00 UTC), REAL perp prices: windows before and after, weekly vs month-end."""
from eng import *
O = []
for c in ("BTC", "ETH"):
    p = pd.read_parquet(H / f"data/perp_{c}.parquet").iloc[:, 0]; l = np.log(p)
    fr = pd.date_range(pd.Timestamp("2019-04-05 08:00", tz="UTC"), p.index[-1] - pd.Timedelta(days=4), freq="7D"); me = fr[(fr + pd.Timedelta(days=7)).month != fr.month]
    for nm, D in (("weekly", fr.difference(me)), ("monthly", me)):
        for a, b in ((-72, -48), (-48, -24), (-24, 0), (-8, 0), (0, 8), (0, 24), (24, 48), (48, 96), (0, 96), (-1, 0), (0, 2)):
            r = (l.reindex(D + pd.Timedelta(hours=b)).to_numpy() - l.reindex(D + pd.Timedelta(hours=a)).to_numpy()) * 100; ok = np.isfinite(r); y = D.year.to_numpy()
            f = lambda m: r[ok & m].mean().round(2); O.append((c, nm, f"{a}..{b}", ok.sum(), f(y > 0), round(r[ok].mean() / r[ok].std() * ok.sum() ** .5, 1), f(y <= 2022), f(y > 2022)))
O = pd.DataFrame(O, columns="c kind win n mean t to22 from23".split()); print(O[(O.t.abs() > 1.5) | (O.win == "0..96")].to_string(index=False))
