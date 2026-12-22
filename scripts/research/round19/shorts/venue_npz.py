"""Pack the extra series (MEXC/Gate/KuCoin first listings; Bybit's early bars of coins later on Binance) in the h1 format."""
from trade import *
import sys
which=sys.argv[1]; pl=pd.read_csv(HERE/"data/v/fetched.csv") if which=="v" and (HERE/"data/v/fetched.csv").exists() else None
arr=[];meta=[];n=0
src=sorted((HERE/"data/v").glob("*.parquet")) if which=="v" else sorted((HERE/"data/byb").glob("*.parquet"))
for p in src:
    d=pd.read_parquet(p); d=d[(d.qv>0).cumsum()>0]
    if len(d)<72: continue
    a=d[["hr","open","high","low","close","qv","fund"]].to_numpy(float)
    if which=="v": ex,b=p.stem.split("_",1); key=f"{ex}:{b}"
    else: key=f"bybitE:{p.stem}"; b=lib.norm_base(p.stem)
    arr.append(a); meta.append((key,n,n+len(a),str(pd.Timestamp(int(a[0,0])*3600,unit="s",tz="UTC")),lib.coin_class(b+"USDT"),int(d.nf.iloc[0]>0))); n+=len(a)
np.save(HERE/f"data/h1_{which}.npy",np.concatenate(arr)); pd.DataFrame(meta,columns="key i0 i1 born cls fund".split()).to_csv(HERE/f"data/h1_{which}_meta.csv",index=False); print(which,len(meta),n,"with funding",sum(m[5] for m in meta))
