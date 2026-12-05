"""Round 8 scout, design dates only. (1) Does EIDO carry anything beyond the S&P 500 for the IDX session (gap and intraday), 2021-2026?
(2) USD/IDR 5-session shock deciles vs next-5-session basket return (2018+, signal bars <= D-1, decile cut points from the design window itself: descriptive)."""
import numpy as np, pandas as pd
from pathlib import Path
import sys; sys.path.insert(0, str(Path(__file__).parent))
from lead_lag_design import ld, basket, asof_prior, BASK, C
S0 = pd.Timestamp("2021-01-01")
def st(t):
    d = pd.read_csv(C/(t+".csv"), index_col=0, parse_dates=True); d = d[(d.index >= S0) & (d.Volume > 0)]
    return d.Open / d.Close.shift(1) - 1, d.Close / d.Open - 1
tks = ["BBCA.JK","BBRI.JK","BMRI.JK","BBNI.JK","ASII.JK","TLKM.JK"]
gap = pd.concat([st(t)[0] for t in tks], axis=1).clip(-.15,.15).mean(axis=1).dropna(); intra = pd.concat([st(t)[1] for t in tks], axis=1).clip(-.15,.15).mean(axis=1).reindex(gap.index)
spx = np.log(ld("^GSPC")).diff().dropna(); eid = np.log(ld("EIDO")).diff().dropna()
j = pd.concat([spx.rename("s"), eid.rename("e")], axis=1).dropna()
beta = np.polyfit(j.s, j.e, 1); j["res"] = j.e - np.polyval(beta, j.s)
D = gap.index; X = pd.DataFrame({"s": asof_prior(j.s, D, 1), "res": asof_prior(j.res, D, 1), "g": gap, "i": intra}).dropna()
print("== (1) blue chips 2021+, n", len(X), "corr(gap,spx)=%.2f corr(gap,eido_resid)=%.2f | corr(intra,spx)=%.2f corr(intra,eido_resid)=%.2f" % (X.g.corr(X.s), X.g.corr(X.res), X.i.corr(X.s), X.i.corr(X.res)))
print("   gap up-days (spx>+1%%): n=%d mean intra %.3f%% ; spx<-1%%: n=%d mean intra %.3f%% ; baseline intra %.3f%%" % ((X.s>.01).sum(), 100*X[X.s>.01].i.mean(), (X.s<-.01).sum(), 100*X[X.s<-.01].i.mean(), 100*X.i.mean()))
print("== (2) USD/IDR 5-session shock deciles")
idr = ld("IDR=X"); idr = idr[(idr > 1000) & (idr < 30000)]; sh = np.log(idr / idr.shift(5)).dropna()
for b in ("banks", "coal", "cpo"):
    r, n = basket(BASK[b]); r = r.dropna(); D = r.index; cum = (1 + r).cumprod(); fwd = pd.Series(cum.shift(-5).values / cum.values - 1, index=D)
    x = asof_prior(sh, D, 1); df = pd.DataFrame({"x": x, "f": fwd}).dropna().iloc[::5]
    lo, hi = df.x.quantile(.1), df.x.quantile(.9)
    print(b, "base %.2f%% n=%d | top-decile weak-rupiah (x>%.3f) %.2f%% n=%d | bottom-decile strong-rupiah %.2f%% n=%d" % (100*df.f.mean(), len(df), hi, 100*df[df.x>=hi].f.mean(), (df.x>=hi).sum(), 100*df[df.x<=lo].f.mean(), (df.x<=lo).sum()))
