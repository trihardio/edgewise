"""Writes the corrected daily returns (1x, after costs) and prints the table for the report."""
import shutil
from etf import *
px = Px(); x = flows(); V = {k: v for k, v in grid(px, signals(x)).items() if k[1] != 4}
def put(n, v, a): v = v.loc[a:"2026-12-22"]; v.rename_axis("date").rename("ret").to_csv(H / f"returns_{n}.csv"); b = v[v.index.year != v.groupby(v.index.year).apply(lambda z: (1 + z).prod()).idxmax()]; print(n, st(v), "| without best year", st(b)["cagr"], "| days up", round(float((v > 0).mean()), 2), "| from", v.index[0].date(), "to", v.index[-1].date(), len(v))
c, W, p, _ = chain(px, V); put("etf_flow_follow_rebuilt", c, "2025-01-01"); print("2x cost", st(px.run(W, .0014)[0], "2025-01-01"))
A = np.mean(list(V.values()), 0); put("etf_flow_average_rebuilt", px.run(A)[0], "2024-03-20"); print("versions averaged", len(V), "2x cost", st(px.run(A, .0014)[0], "2024-03-20")); print("average, 2025 on", st(px.run(A)[0], "2025-01-01"))
d = pd.read_csv(H / "data/my_drain.csv", index_col=0, parse_dates=True)["ret"]; put("exchange_drain_rebuilt", d, "2024-01-01")
i = d.index.intersection(c.index); print("drain and ETF average, correlation", round(d[i].corr(px.run(A)[0][i]), 2))
