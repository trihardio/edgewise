from lab import *
D=pd.read_parquet("data/sw_rot.parquet"); m=pd.read_pickle("data/sw_rot.pkl"); D.columns=range(D.shape[1])
print("equal weight of all", {k:round(float(v),2) for k,v in stat(D["2020":].mean(axis=1)).items()}, years(D["2020":].mean(axis=1)))
for how in ("mar","sharpe","cagr"):
    for k in (1,20,200):
        x,p=rolling(D,2020,k=k,how=how); s=stat(x); print(how,k,{a:round(float(b),2) for a,b in s.items()},years(x))
Y=(np.exp(np.log1p(D).groupby(D.index.year).sum())-1)*100
for ax in "U K lb gate H inv adj".split():
    for v,g in m.groupby(ax): print(f"{ax}={v!s:7} sr {g.sr.astype(float).median():.2f} cagr {g.cagr.astype(float).median():.0f}"," ".join(f"{str(y)[2:]}:{Y.loc[y,g.index].median():+.0f}" for y in Y.index))
