import warnings; warnings.filterwarnings('ignore')
from rebuild import *
import glob
now,_=flows()
for f in sorted(glob.glob(str(L/"data/wb/all_*.csv"))):
    try:
        o,_n=flows(f); j=o.index.intersection(now.index); d=(o.loc[j]-now.loc[j]).abs(); print(f[-18:],"newest day",o.index[-1].date(),"days",len(j),"largest flow gap",d.max().round(6).to_dict(),"days differing",int((d["index"]>1e-4).sum()))
    except Exception as e: print(f[-18:],repr(e)[:200])
for f in sorted(glob.glob(str(L/"data/wb/uv*_20[12]*.csv"))+glob.glob(str(L/"data/wb/z*.csv"))+glob.glob(str(L/"data/wb/u[wrs]*.csv"))):
    try: d=pd.read_csv(f,dtype=str); c=[k for k in d.columns if "Date" in k][0]; print(f.split("/")[-1],"newest",pd.to_datetime(d[c],errors="coerce").max().date())
    except Exception as e: print(f.split("/")[-1],repr(e)[:80])
fl,oo,dt,rf,ix=setup(); z=np.load(H/"data/reb.npz"); q,s=z["q"],z["s"]; b=rf.to_numpy()*dt; m=(ix>="2011-01-01")&(ix<="2026-12-18")
y=pd.read_parquet(R/"round19/us_leverage/data/yahoo.parquet"); print([k for k in ("TQQQ","UPRO") if ("Open",k) in y.columns]); 
if ("Open","TQQQ") in y.columns: T=pd.DataFrame({k:y["Open"][k]*y["Adj Close"][k]/y["Close"][k] for k in ("TQQQ","UPRO")})
else:
    g=pd.read_parquet(L/"data/yh_etf.parquet"); g=g[g.sym.isin(["TQQQ","UPRO"])]; T=g.pivot_table(index="d",columns="sym",values="o")
T.index=pd.to_datetime(T.index).astype("datetime64[ns]"); T=T.reindex(ix); t=(T.shift(-1)/T-1).fillna(0); print("biggest TQQQ, UPRO open to open",t.abs().max().round(2).to_dict())
for size in (1,1.5,2):
    for c in (5e-4,1e-3):
        a,d=size*q/3,size*s/3; k=np.minimum(1,1/np.maximum(a+d,1e-9)); a,d=a*k,d*k
        r=pd.Series(a*t.TQQQ.to_numpy()+d*t.UPRO.to_numpy()+(1-a-d)*b-c*(np.abs(np.diff(a,prepend=0))+np.abs(np.diff(d,prepend=0))),ix)[m]; print("size",size,"cost",c,{k:round(float(v),2) for k,v in stats(r,pd.Series(b,ix)).items()}); 
        if size==2 and c==5e-4: print(" ".join(f"{u}:{100*((1+g).prod()-1):.1f}" for u,g in r.groupby(r.index.year)))
