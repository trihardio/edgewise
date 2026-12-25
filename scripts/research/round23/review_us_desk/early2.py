import pandas as pd,numpy as np; from pathlib import Path
H=Path(__file__).resolve().parent; b=pd.read_parquet(H/"data/early.parquet"); print(b.columns.tolist(),len(b)); tc=[c for c in b if "time" in c or c in("ts","t")][0]; b["t"]=pd.to_datetime(b[tc],utc=True).dt.tz_convert("America/New_York"); b["m"]=b.t.dt.hour*60+b.t.dt.minute-570
o=b.sort_values("t").groupby(["j","a0"]); f=o.first(); print("first bar minute",f.m.value_counts().sort_index().to_dict()); r1=1/f.eo-1; res={"open":r1}
for k in (1,2,5,10):
    x=b[b.m>=k].sort_values("t").groupby(["j","a0"]).open.first().reindex(f.index); res[f"09:{30+k}"]=(1+r1)*f.open/x-1
r=pd.DataFrame(res); w=f.w
print("equal weight, table's open to close; entry at the first trade from that minute on"); print((100*r).agg(["mean","median","count"]).round(2).to_string()); print("t",{k:round(v.mean()/v.std()*v.count()**.5,1) for k,v in r.items()}); print("weighted",{k:round(100*np.nansum(v*w)/w[v.notna()].sum(),2) for k,v in r.items()}); print((100*r).groupby(f.y).mean().round(2).to_string())
v=b[b.m==0].groupby(["j","a0"]).first(); print("first minute: high-low half range as a share of the open, median bps",round(5000*((v.high-v.low)/v.open).median(),1),"vwap of the minute (hlc/3) against the open, mean bps",round(1e4*(((v.high+v.low+v.close)/3)/v.open-1).mean(),1),"dollars median",round((v.volume*v.open).median()))
