"""Prices of dead members from the SEC fails-to-deliver file (each row carries the previous session's close). Raw, unadjusted."""
from pathlib import Path
import duckdb, pandas as pd, numpy as np
D = Path(__file__).resolve().parent; O = D.parents[1] / "round19/us_factory/data"; c = duckdb.connect(); c.execute("set memory_limit='600MB'")
print(c.execute(f"describe select * from '{O}/ftd.parquet'").df()[["column_name", "column_type"]].values.tolist()); print(c.execute(f"select * from '{O}/ftd.parquet' limit 3").df())
L = "ALTR ALXN APOL ATVI BMC CA CELG CEPH CERN CTRX CTXS DELL DISCA DISH DTV ENDP ESRX FLIR FOXA NWSA FWLT GMCR JOYG LIFE LLTC LMCA MICC MXIM MYL NIHD NUAN RIMM SGEN SHLD SHPG SIAL SNDK SPLK SPLS STRZA VIAB VMED WCRX WFM XLNX YHOO".split()
c.register("w", pd.DataFrame({"tk": L})); f = c.execute(f"select f.sym sy, f.cusip cu, f.s::date::timestamp s, median(f.p)::double p from '{O}/ftd.parquet' f join w on f.sym=w.tk group by 1,2,3 order by 1,3").df()
f.to_parquet(D / "data/src_ftd.parquet"); print(len(f)); days = pd.read_parquet(D / "data/yh/QQQ.parquet").index; days = days[days >= "2009-01-02"]
for t in L:
    g = f[f.sy == t]
    if not len(g): print(t, "NONE"); continue
    out = []
    for cu, h in g.groupby("cu"):
        h = h[(h.p > 0)]; i = np.searchsorted(days, h.s) - 1; q = pd.Series(np.nan, range(len(days))); q.iloc[i[i >= 0]] = h.p.values[i >= 0]; v = q.dropna()
        if len(v) < 20: continue
        x = v.pct_change(); j = x[(x.abs() > .22)]; out.append(f"{cu} {str(days[v.index[0]])[:10]}..{str(days[v.index[-1]])[:10]} n{len(v)} cov{len(v) / (v.index[-1] - v.index[0] + 1):.2f} " + ",".join(f"{str(days[k])[2:10]}:{v[k] / v.shift()[k]:.3f}" for k in j.index[:9]))
    print(t, " || ".join(out)[:330])
