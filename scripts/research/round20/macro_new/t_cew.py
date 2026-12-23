"""Is the carry in my currency returns really paid? WisdomTree's emerging currency fund holds the forwards and T-bills: compare it with an equal basket of the same currencies from policy rates."""
from t_fx6 import *
yv = pd.read_parquet(net.D / "yf.parquet"); c = yv["CEW|Close"].dropna(); print("CEW", c.index[0], c.index[-1], len(c)); f = c.pct_change()
BK = ["MXN", "BRL", "CLP", "COP", "ZAR", "PLN", "HUF", "TRY", "ILS", "CNY", "KRW", "THB", "INR", "PHP", "MYR", "IDR"]; m = R[BK].mean(axis=1) + P.USD.shift(1) / 252; sp = spotr[BK].mean(axis=1)
d = pd.concat([f.rename("cew"), m.rename("mine"), sp.rename("spot")], axis=1).dropna(); w = d.resample("ME").sum(); print("monthly corr", round(w.corr().iloc[0, 1], 2), "| % a year: fund", round(w.cew.mean() * 1200, 2), "mine", round(w.mine.mean() * 1200, 2), "spot only", round(w.spot.mean() * 1200, 2), "| fund fee 0.55")
print((w.groupby(w.index.year).sum() * 100).round(1).T.to_string())
