"""Forced end-of-day trade of leveraged funds on ES/NQ: size known at 15:30 = last night's fund money x (L^2-L) x today's move, over the dollars traded in the last half hour."""
import pandas as pd, numpy as np, warnings
from pathlib import Path
warnings.filterwarnings("ignore"); D = Path(__file__).parent / "data"; p = pd.read_pickle(D / "panel.pkl"); C = 1e-4  # one basis point a side: a tick plus commission on the micro contract
def t(x): x = x.dropna(); return f"{x.mean()*1e4:6.1f}bp t{x.mean()/x.std()*len(x)**.5:5.1f} win{(x>0).mean():.2f} n{len(x)}"
for s, u in (("NQ", "NDX"), ("ES", "SPX")):
    x = pd.read_parquet(D / f"{s}_marks.parquet"); x = x[x["16:00"].notna() & x["15:30"].notna() & x["09:30"].notna()]; pc = x["16:00"].shift(1); r = x["15:30"] / pc - 1
    reb = p["reb"][u].shift(1).reindex(x.index, method="ffill"); need = reb * r; size = need / x.dv30.shift(1).rolling(20).mean(); g = np.sign(r); print(s, "need/$ last half hour: median %.3f p95 %.3f" % (size.abs().median(), size.abs().quantile(.95)), "by year", size.abs().groupby(x.index.year).median().round(3).to_dict())
    q = size.abs().rolling(250, min_periods=60).rank(pct=True); nx = x.shift(-1); roll = (x["18:05"] / x["16:00"] - 1).abs() > .02
    leg = {"15:30>16:00": x["16:00"] / x["15:30"] - 1, "15:45>16:00": x["16:00"] / x["15:45"] - 1, "15:50>16:00": x["16:00"] / x["15:50"] - 1, "16:00>18:05": x["18:05"] / x["16:00"] - 1, "16:00>next09:30": nx["09:30"] / x["16:00"] - 1, "16:15>next09:30": nx["09:30"] / x["16:15"] - 1, "next09:30>10:00": nx["10:00"] / nx["09:30"] - 1, "next09:30>16:00": nx["16:00"] / nx["09:30"] - 1}
    for k, v in leg.items():
        v = v.where(~roll) if "16:00>" in k and k != "15:30>16:00" and "next" in k else v; y = g * v
        print(f"{k:16}", "all", t(y), "| q<.5", t(y[q < .5]), "| .5-.8", t(y[(q >= .5) & (q < .8)]), "| >.8", t(y[q >= .8]), "| >.8 2017-21", t(y[(q >= .8) & (y.index.year < 2022)]), "| 22-26", t(y[(q >= .8) & (y.index.year > 2021)]))
