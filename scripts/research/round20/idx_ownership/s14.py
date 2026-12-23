"""Sharper versions of 'foreigners are buying this one': own-history percentile, flow left after price, persistence in days, flow per float, price impact of selling."""
import numpy as np, pandas as pd, panel, lib
from t1 import *
F, M, u = ingredients(); r = lambda x: x.where(u).rank(axis=1, pct=True); g = tide > .6; st = "2020-08-03"; rows = []
sh = lambda n: net.rolling(n).sum()/val.rolling(n).sum(); lst = pd.read_parquet(panel.D/"p_listed.parquet").ffill(); mc = lst*m["close"].ffill()
hist = lambda n: sh(n).rolling(500, min_periods=120).rank(pct=True); pos = (net > 0).where(m["traded"]).rolling(60, min_periods=20).mean(); f60, m60 = r(sh(60)), r(C/C.shift(60)-1)
b = (f60.sub(f60.mean(axis=1), axis=0)*m60.sub(m60.mean(axis=1), axis=0)).mean(axis=1)/m60.var(axis=1); res = f60.sub(m60.mul(b, axis=0)); part = ((fb+fs)/2/val).where(m["traded"]).rolling(60).mean(); hi = C/C.rolling(250, min_periods=120).max(); acc = sh(20)-sh(120)
S = {"base": F*M, "own-history pct 60": r(hist(60))*M, "own-history pct 120": r(hist(120))*M, "flow left after price": r(res)*M, "days bought 60": r(pos)*M, "flow/mcap 120": r(net.rolling(120).sum()/mc)*M, "base, foreign share>5%": (F*M).where(part > .05), "base, foreign share>15%": (F*M).where(part > .15), "base x near high": F*M*r(hi), "flow x near high": F*r(hi), "flow accel x mom": r(acc)*M, "base, 20d flow>0": (F*M).where(net.rolling(20).sum() > 0), "base, not up>100% in 60d": (F*M).where(C/C.shift(60) < 2), "base x low vol": F*M*(1.2-r(C.pct_change(fill_method=None).rolling(60).std()))}
for k, s in S.items():
    for gn, gg in (("", None), ("|tide", g)): lib.run(m, s, f"s14 {k}{gn}", rows, n=10, every=20, start=st, gate=gg)
print(pd.DataFrame(rows).to_string(index=False))
