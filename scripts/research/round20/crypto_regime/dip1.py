"""Market drops when coins move as one: buy the basket at the next open? Spot panel 2017-08 on (dead coins in), so 2018-19 is outside the perp archive."""
import numpy as np, pandas as pd
from lib import *
T = R19 / "trend/data"; g = lambda k: pd.read_parquet(T / f"spot_{k}.parquet").astype(np.float32)
c, o, q = g("close"), g("open"), g("qv"); c.index = o.index = q.index = pd.DatetimeIndex(c.index).tz_localize(None).normalize()
bad = [k for k in c if k.replace("USDT", "") in ("USDC", "BUSD", "TUSD", "PAX", "USDP", "DAI", "FDUSD", "UST", "USTC", "USDS", "USDSB", "EUR", "GBP", "AUD", "PAXG", "XAUT", "AEUR", "EURI", "USDE", "XUSD", "USD1", "BFUSD", "SUSD", "RLUSD") or k.endswith(("UPUSDT", "DOWNUSDT", "BULLUSDT", "BEARUSDT"))]
c, o, q = (x.drop(columns=bad) for x in (c, o, q)); r = c.pct_change(fill_method=None); med = q.rolling(30, min_periods=20).median(); rk = med.rank(axis=1, ascending=False); u = (rk <= 40) & (med > 5e5)
mk = r.where(u.shift(1, fill_value=False)).mean(axis=1); z30 = (r / r.rolling(30, min_periods=20).std()).where(u)
corr90 = (z30.mean(axis=1) ** 2).rolling(90, min_periods=60).mean(); st = corr90.rolling(730, min_periods=120).rank(pct=True)
f1 = (o.shift(-1) / o - 1).fillna(c / o - 1)
bas = pd.DataFrame({H: sum((f1.shift(-1 - i).where(u)).mean(axis=1) for i in range(H)) for H in (1, 3, 5, 10)})     # bought at the open after the drop day
btc = pd.DataFrame({H: o.BTCUSDT.shift(-1 - H) / o.BTCUSDT.shift(-1) - 1 for H in (1, 3, 5, 10)})
z = mk / mk.rolling(60, min_periods=30).std().shift(1)
if __name__ == "__main__":
    print("coins in basket by year", u.sum(axis=1).groupby(u.index.year).mean().round(0).to_dict()); print("state>2/3 days", (st > 2 / 3).groupby(st.index.year).sum().to_dict())
    sd = pd.cut(st, [0, 1 / 3, 2 / 3, 1.01], labels=["low", "mid", "high"])
    for k in (1., 1.5, 2., 2.5):
        d = z < -k; t = pd.DataFrame({f"alt{H}": (100 * bas[H])[d].groupby(sd[d], observed=False).mean() for H in bas} | {f"btc{H}": (100 * btc[H])[d].groupby(sd[d], observed=False).mean() for H in btc}); t["n"] = d.groupby(sd, observed=False).sum(); print(f"drop z<-{k}: mean % after, by state"); print(t.round(2).to_string())
    print("no drop needed, all days"); print(pd.DataFrame({f"alt{H}": (100 * bas[H]).groupby(sd, observed=False).mean() for H in bas}).round(2).to_string())
    d = (z < -1.5) & (st > 2 / 3); y = pd.DataFrame({"n": d.groupby(d.index.year).sum(), "alt3 %": (100 * bas[3][d]).groupby(bas.index[d].year).mean(), "alt5 %": (100 * bas[5][d]).groupby(bas.index[d].year).mean(), "all alt3 %": (100 * bas[3]).groupby(bas.index.year).mean()}); print(y.round(2).to_string())
