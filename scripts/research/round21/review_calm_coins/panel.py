"""Daily bars and funding from raw hourly files, one coin at a time. Own build, no lab code."""
import pandas as pd,numpy as np,glob,os
R="scripts/research/round21/review_calm_coins/data/"; V="data/cache/binance_vision/"
out={k:{} for k in ("open","high","low","close","qv","nb","fund")}; span=[]
for f in sorted(glob.glob(V+"perp_1h/*.parquet")):
    s=os.path.basename(f)[:-8]; d=pd.read_parquet(f)
    if "time" in d.columns: d=d.set_index("time")
    d=d[~d.index.duplicated()].sort_index(); d=d[(d.open>0)&(d.close>0)]
    g=d.groupby(d.index.floor("D"))
    out["open"][s]=g.open.first(); out["high"][s]=g.high.max(); out["low"][s]=g.low.min(); out["close"][s]=g.close.last(); out["qv"][s]=g.quote_volume.sum(); out["nb"][s]=g.close.size()
    span.append((s,d.index.min(),d.index.max(),len(d)))
    fs=[pd.read_parquet(V+x+s+".parquet") for x in ("funding/","funding_archive/") if os.path.exists(V+x+s+".parquet")]
    if fs:
        fs=[(z.set_index("t") if "t" in z.columns else z).rate for z in fs]
        z=pd.concat(fs); z.index=pd.to_datetime(z.index,utc=True,unit=None if "datetime" in str(z.index.dtype) else "ms").round("min")
        z=z[~z.index.duplicated()].sort_index()
        out["fund"][s]=z.groupby((z.index-pd.Timedelta("1s")).floor("D")).sum()
S=pd.DataFrame(span,columns=["s","a","b","n"]); S.to_csv(R+"span.csv",index=False)
for k,v in out.items():
    p=pd.DataFrame(v); p.index=pd.to_datetime(p.index,utc=True); p.astype("float32" if k in("nb",) else "float64").to_parquet(R+k+".parquet"); print(k,p.shape,p.index.min(),p.index.max())
print(S.b.dt.strftime("%Y-%m").value_counts().sort_index().to_string()); print("no funding",[s for s in S.s if s not in out["fund"]])
o=pd.DataFrame({k:pd.read_parquet(R+k+".parquet").count(axis=1) for k in ("close","fund")}); print(o.groupby(o.index.year).last())
