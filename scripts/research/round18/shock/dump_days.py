"""Coin DUMP bars on held Flow Book shorts, averaged by day, because the bars cluster. Design."""
import numpy as np
import pandas as pd
import events as V, flow as F
M = V.Mkt("design"); h, full, g, w, s = F.hourly(M, "design"); n = len(h); wh = np.repeat(w[: n // 24], 24, 0)
d = pd.DataFrame([(M.idx[i].floor("D"), -(M.o[i + 25, j] / M.o[i + 1, j] - 1) * 100) for i, j in V.coin(M)["DUMP"] if i < n - 80 and M.idx[i] >= pd.Timestamp("2020-09-01", tz="UTC") and wh[i + 1, j] < 0], columns=["d", "x"])
k = d.groupby("d").x.mean()
t = f"events {len(d)}, days {len(k)}, short's next 24h by day {k.mean():.2f}% t {k.mean()/k.std()*len(k)**.5:.2f}; by event {d.x.mean():.2f}%"
(V.H / "out/dump_days.txt").write_text(t + "\n"); print(t)
