"""Stage 11: is a missing positioning fact itself a look into the future?"""
from base import *
P = Panel(); W = pd.read_parquet(ME / "data/wide.parquet", columns=["d", "s", "rank", "oi7", "oi_qv", "ls7", "flow_us7", "nbuy7", "pr7", "sp7", "vol30", "y14"])
yr = P.idx.year.to_numpy()[W.d.to_numpy().astype(int)]; W["yr"] = yr; W = W[W.yr >= 2022]
b = pd.cut(W["rank"], [0, 40, 80, 100, 120, 150, 200, 300])
print((W[["oi_qv", "ls7", "flow_us7", "nbuy7", "pr7", "sp7"]].notna().groupby(b).mean() * 100).round(0).to_string())
W["has"] = W.oi_qv.notna()
print((W.groupby([b, "has"]).y14.mean().unstack() * 100).round(2).to_string())
R = P.rank.to_numpy(); fut = np.full(R.shape, np.nan)
for t in range(len(R) - 30):
    fut[t] = np.nanmin(np.where(np.isnan(R[t + 1:t + 31]), 999, R[t + 1:t + 31]), 0)
past = pd.DataFrame(np.nan_to_num(R, nan=999)).cummin().to_numpy()
W["f100"] = fut[W.d.to_numpy().astype(int), W.s.to_numpy().astype(int)] <= 100; W["p100"] = past[W.d.to_numpy().astype(int), W.s.to_numpy().astype(int)] <= 100
x = W[W["rank"] > 120]; print("never yet in top 100: share with data, by whether it enters within 30 days", x[~x.p100].groupby("f100").has.mean().round(2).to_dict())
