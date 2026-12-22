import numpy as np
import pandas as pd
from scipy.stats import norm, skew, kurtosis
from common import H
for m in ("design", "sealed"):
    h = pd.read_parquet(H / f"cache/inventory_{m}_h.parquet")
    d = h.ret.groupby(h.index.floor("D")).sum()
    tr = pd.read_csv(H / f"inventory_{m}_trades.csv", parse_dates=["t", "out"])
    sr = d.mean() / d.std()
    N, v = 394, 0.05 ** 2                                                            # spread of daily Sharpe across the cells, a generous guess stated in the report
    e = v ** .5 * ((1 - .5772) * norm.ppf(1 - 1 / N) + .5772 * norm.ppf(1 - 1 / (N * np.e)))
    dsr = norm.cdf((sr - e) * (len(d) - 1) ** .5 / (1 - skew(d) * sr + (kurtosis(d, fisher=False) - 1) / 4 * sr ** 2) ** .5)
    print(m, "days", len(d), "| mean green day %.3f%% mean red day %.3f%% median red %.3f%% red days worse than -0.05%%: %.1f%%" % (d[d > 0].mean() * 100, d[d < 0].mean() * 100, d[d < 0].median() * 100, (d < -.0005).mean() * 100),
          "| Sharpe %.1f (year) DSR %.3f | longest red run %d days | longest under water %d days" % (sr * 365 ** .5, dsr, max(len(list(g)) for k, g in __import__("itertools").groupby(d < 0) if k), (lambda e: max(len(list(g)) for k, g in __import__("itertools").groupby(e < e.cummax()) if k))((1 + d).cumprod())))
    if m == "design":
        for q in (1, 0):
            z = d[d.index.quarter % 2 == q]; w = tr[tr.t.dt.quarter % 2 == q]
            print("  ", "odd" if q else "even", "green %.1f%% yr %.1f%% win %.1f%% net %.2f%% n %d" % ((z > 0).mean() * 100, z.mean() * 36525, (w.net > 0).mean() * 100, w.net.mean() * 100, len(w)))
    mo = (d.resample("ME").sum() * 100).round(2)
    print("   red months:", {k.strftime("%Y-%m"): float(x) for k, x in mo[mo < 0].items()}, "| last 12 months %.2f%%" % (d[-365:].sum() * 100))
    print("   worst trades", tr.nsmallest(4, "net")[["sym", "t", "net"]].assign(t=lambda x: x.t.dt.strftime("%Y-%m-%d"), net=lambda x: (x.net * 100).round(1)).to_numpy().tolist(), "dead legs", int(tr.dead.sum()))
    if m == "sealed":
        x = d["2025-10-09":"2025-10-13"] * 100
        print("   10 Oct 2025:", x.round(3).to_dict(), tr[(tr.out >= "2025-10-10") & (tr.out < "2025-10-12")].shape[0], "closes")
