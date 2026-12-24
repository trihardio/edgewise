"""Where my Crash Net and the lab's file differ. The lab averages the round 20 reviewer's stored versions: Bybit-only coins in its list, other exit bar."""
import numpy as np
import pandas as pd

from cn_sim import D, GRID, H, R, Book

d = pd.read_parquet(R / "round20/review_statarb/data/uni.parquet")
d = d[d.day >= "2021"]
print("Bybit-only share of the reviewer's coin days by rank, %:", d.groupby(pd.cut(d.rk, [0, 20, 40, 100]), observed=True).ex.apply(lambda e: round(100 * float((e == "bybit").mean()), 1)).to_dict())
lab = pd.read_csv(R / "round22/paper_gap/returns_crash_net_average.csv", parse_dates=["date"]).set_index("date").ret
lab.index = lab.index if lab.index.tz else lab.index.tz_localize("UTC")
V = np.load(R / "round20/review_statarb/data/V_ev_0.001_1.npy")
V = V if V.shape[0] == 384 else V.T
m = pd.Series(V.mean(0), pd.date_range("2020-01-01", periods=V.shape[1], tz="UTC")).reindex(lab.index)
print("lab file against the mean of the reviewer's stored versions, largest gap:", float((m - lab).abs().max()))
B = Book()
a = pd.DataFrame({str(g): B.run(g) for g in GRID}).mean(axis=1)
z = pd.concat([a, lab], axis=1).dropna()
g = z.iloc[:, 0] - z.iloc[:, 1]
print("mine minus lab, points by year:", {int(y): round(100 * float(x.sum()), 1) for y, x in g.groupby(g.index.year)})
print("largest days:", {str(k.date()): round(100 * float(g[k]), 2) for k in g.abs().sort_values(ascending=False).index[:6]})
