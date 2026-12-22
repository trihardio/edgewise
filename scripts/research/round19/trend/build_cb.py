from pathlib import Path
import pandas as pd, numpy as np
H=Path(__file__).resolve().parent/"data"; out={k:{} for k in("open","high","low","close","qv")}
for f in sorted((H/"cb").glob("*.parquet")):
    d=pd.read_parquet(f); d=d[(d.vol>0)&(d.low>0)]; d=d[d.index<"2026-12-22"]; d["qv"]=d.vol*d.close
    seg=(d.index.to_series().diff()>pd.Timedelta(days=3)).cumsum().to_numpy()
    for g,x in d.groupby(seg):
        if len(x)<5: continue
        for k in out: out[k][f"{f.stem}USDT"+("" if g==0 else f"#{g}")]=x[k]
for k,v in out.items(): m=pd.DataFrame(v).sort_index().astype(np.float32); m.to_parquet(H/f"cb_{k}.parquet")
c=m; o=pd.read_parquet(H/"cb_open.parquet");cl=pd.read_parquet(H/"cb_close.parquet"); g=(o/cl.shift(1)).stack(); print(cl.shape, cl.notna().sum(axis=1).resample("YE").last().to_dict()); r=(cl/cl.shift(1)).stack();print(r.nlargest(12).round(1).to_string()); q=pd.read_parquet(H/"cb_qv.parquet").rolling(30).median();print(q.iloc[-1].describe().round(0).to_string())
