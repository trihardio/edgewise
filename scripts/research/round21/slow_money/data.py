"""Daily total returns in dollars for the slow account, 1968 on, and the monthly state variables. `python data.py` builds data/rets.parquet."""
from pathlib import Path

import numpy as np
import pandas as pd

ME = Path(__file__).parent
R = ME.parents[1]


def gold_1968(days):
    g = pd.read_csv(ME / "data/audem.csv", skiprows=10, header=None, usecols=[0, 1], names=["d", "v"], encoding="utf-8-sig")
    g = pd.Series(pd.to_numeric(g.v, errors="coerce").values, pd.to_datetime(g.d)).dropna()
    fx = pd.read_parquet(R / "round20/macro_new/data/bis_xru.parquet", columns=["DE"]).DE.dropna()
    usd = (g / 1.95583 / fx.reindex(g.index, method="ffill", limit=5) / 32.1507).dropna()  # the BIS states marks as euro: fixed rate
    return usd.reindex(days, method="ffill", limit=7)


def build():
    P = pd.read_parquet(R / "round19/us_leverage/data/panel.parquet").loc["1968-06-18":]
    days = P.index
    g = gold_1968(days)
    print("gold USD", g.loc["1974-12-30"], g.loc["1980-01-21"], g.loc["1998-12-30"])
    old = g.pct_change()
    old.iloc[0] = 0
    X = P[["SPX", "NDX", "LTB", "ITB", "cash"]].copy()
    fee = np.where(days < "2004-11-18", .004 / 252, 0)  # what the fund would have cost before it existed
    X["GLD"] = P.GLD.where(days > "2000-09-01", old) - fee
    X.loc[(days >= "1999-01-01") & (days <= "2000-09-01"), "GLD"] = np.nan  # filled below from monthly data
    m = pd.read_csv(ME / "data/goldm.csv")
    m = pd.Series(m.Price.values, pd.to_datetime(m.Date) + pd.offsets.MonthEnd(0)).loc["1998-12":"2000-08"]
    lvl = pd.concat([pd.Series({pd.Timestamp("1998-12-30"): g.loc["1998-12-30"]}), m.loc["1999-01":"2000-07"], pd.Series({pd.Timestamp("2000-09-01"): 277.0})])
    lv = np.exp(np.log(lvl).reindex(lvl.index.union(days)).interpolate("time")).reindex(days)
    gap = X.GLD.isna()
    X.loc[gap, "GLD"] = lv.pct_change()[gap]
    b = pd.read_csv(R / "round19/idx52w/data/btc.csv", index_col=0, parse_dates=True)
    bc = b[[c for c in b if c.lower() == "close"][0]]
    X["BTC"] = bc.reindex(days, method="ffill").pct_change()
    j = pd.read_parquet(R / "round20/idx_regime/data/y/_JKSE.parquet", columns=["Close"]).Close
    fx = pd.read_parquet(R / "round20/macro_new/data/bis_xru.parquet", columns=["ID"]).ID.dropna()
    fx = fx.reindex(fx.index.union(days)).ffill()
    X["IDR"] = fx.reindex(days).pct_change()  # rupiah a dollar
    X["JK"] = j.reindex(j.index.union(days)).ffill().reindex(days).pct_change()  # rupiah, price only
    return X


def monthly(days):
    """State at each month end, using only what was printed by then."""
    s = pd.read_csv(ME / "data/shiller.csv", index_col=0, parse_dates=True)
    F = pd.read_parquet(R / "round19/us_leverage/data/fred.parquet", columns=["DGS10", "DTB3"]).ffill()
    cpi = s["Consumer Price Index"].replace(0, np.nan)
    me = pd.date_range("1968-06-30", days[-1] + pd.offsets.MonthEnd(0), freq="ME")
    lag = lambda x, k: pd.Series(x.values, x.index + pd.offsets.MonthEnd(0) + pd.offsets.MonthEnd(k)).reindex(me, method="ffill")
    y10, tb = F.DGS10.resample("ME").last().reindex(me), F.DTB3.resample("ME").last().reindex(me)
    pe = lag(s.PE10.replace(0, np.nan).dropna(), 1)            # month average, one month old
    inf1, inf10 = lag(cpi.pct_change(12) * 100, 2), lag((cpi / cpi.shift(120)) ** .1 * 100 - 100, 2)
    return pd.DataFrame({"ecy": 100 / pe - (y10 - inf10), "real10": y10 - inf1, "realbill": tb - inf1, "slope": y10 - tb})


if __name__ == "__main__":
    X = build()
    X.astype("float64").to_parquet(ME / "data/rets.parquet")
    M = monthly(X.index)
    M.to_parquet(ME / "data/state.parquet")
    print({c: str(X[c].first_valid_index())[:10] for c in X})
    a = X.drop(columns="IDR")
    n = a.groupby(a.index.year // 10 * 10)
    print(pd.DataFrame({c: n[c].apply(lambda v: (1 + v).prod() ** (252 / max(v.count(), 1)) - 1) for c in a}).round(3).to_string())
    print("zero share\n", n.apply(lambda d: (d == 0).mean()).round(3).to_string())
    print("max abs", X.abs().max().round(3).to_dict())
    print(M.iloc[[0, 60, 150, 300, -2]].round(2).to_string())
