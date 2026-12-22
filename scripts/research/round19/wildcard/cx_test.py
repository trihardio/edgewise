"""Each odd coin fact alone: top fifth minus bottom fifth, held 14 days, real costs and funding; sign picked each year from earlier years."""
import sys, warnings; warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True
import numpy as np, pandas as pd, yh, pathlib
sys.path.insert(0, str(yh.H.parents[1] / "flowbook"))
from lib import Panel, fifths, hold, pnl, stat, base
P = Panel(); u = P.uni(80); B = pnl(P, base(P)); F = {}
for f in sorted(yh.H.glob("cxf_*.parquet")):
    x = pd.read_parquet(f); x.index = pd.DatetimeIndex(x.index).tz_localize("UTC") if x.index.tz is None else x.index
    F[f.stem[4:]] = x.reindex(index=P.idx, columns=P.cols).astype(float)
F["price"] = np.log(P.c); r = P.c.pct_change(fill_method=None)
F["wkday"] = sum(r.shift(7 * k - 1) for k in range(1, 9)) / 8       # same weekday as tomorrow
F["nightday"] = F["night"] - F["usret"]
for k in ("circ", "asia", "us", "benf", "pent"): F["d_" + k] = F[k] - F[k].shift(28)
rows = []
for k, x in F.items():
    H = 1 if k == "wkday" else 14; T = hold(fifths(P, x.where(u)), H); g = pnl(P, T, 0); n = pnl(P, T); s = pnl(P, -T)
    y = pd.DataFrame({"p": n, "m": s}); y = y[y.index >= "2020-06-01"]; ch = []
    for yr in range(2022, 2027):
        h = y[y.index.year < yr]; b = "p" if h.p.mean() > h.m.mean() else "m"; ch.append(y.loc[y.index.year == yr, b])
    c = pd.concat(ch); st = stat(c); by = " ".join(f"{100 * ((1 + v).prod() - 1):+.0f}" for _, v in c.groupby(c.index.year)); cc = np.corrcoef(c, B.reindex(c.index))[0, 1]
    g = g[g.index >= "2020-06-01"]; rows.append((k, round(stat(g)["sr"], 2), round(st["sr"], 2), round(st["cagr"], 1), round(st["dd"], 1), by, round(cc, 2)))
print(pd.DataFrame(rows, columns="fact gross_sr chain_sr cagr dd y22_26 corr_flow".split()).to_string(index=False))
