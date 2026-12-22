"""Marginal effect of each grid axis: median return by year for each value."""
import sys
from lab import *
name=sys.argv[1]; D=pd.read_parquet(f"data/sw_{name}.parquet").astype(np.float32); m=pd.read_pickle(f"data/sw_{name}.pkl").rename(columns={"mR":"R"})
Y=(np.exp(np.log1p(D).groupby(D.index.year).sum())-1)*100
Y.columns=m.index
for ax in ("N","k","units","reg","sreg","top","score","flt","maxpos","flat","kk","age","agemax","risk"):
    if ax in m and m[ax].nunique()>1:
        for v,g in m.groupby(ax): print(f"{ax}={v!s:8}", "R",round(g.R.mean(),2), "sr",round(g.sr.astype(float).median(),2)," ".join(f"{str(y)[2:]}:{Y.loc[y,g.index].median():+.0f}" for y in Y.index))
