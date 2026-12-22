"""Fetch 1m bars of every coin-day with a premium low under -1.5% that is not on disk (thinner coins the first filter dropped). Usage: more1m.py sealed|design"""
import sys, numpy as np, pandas as pd, bt
from concurrent.futures import ThreadPoolExecutor
from fetch_spot import kl
mode=sys.argv[1]; D=bt.Data(mode); sp=dict(pd.read_csv(bt.H/f"cache/{mode}_syms.csv").to_numpy())
have=set(map(tuple,pd.read_csv(bt.H.parents[1]/f"round17/gap/cache/{'m1b' if mode=='sealed' else 'm1a'}.log.csv")[["sym","day"]].astype(str).to_numpy()))
for f in (bt.H/"cache").glob(f"{mode}_x1m*.parquet"):
    z=pd.read_parquet(f,columns=["sym","t"]).iloc[::1440]; have|=set(zip(z.sym,z.t.dt.strftime("%Y-%m-%d")))
Q=[]; a=bt.WIN[mode][0]
for j,s in enumerate(D.syms):
    f=bt.H.parents[3]/f"data/cache/binance_vision/premium_1h/{s}.parquet"
    if not f.exists(): print("no premium file",s); continue
    p=pd.read_parquet(f,columns=["p_low"]).p_low
    p=p[(p<-.015)&(p.index>=a)&(p.index<=D.idx[-1])]; u=D.idx.searchsorted(p.index.as_unit("ns"))
    c=np.r_[0,np.cumsum((D.pv[:,j]>=5e6)&(D.sv[:,j]>=1e6)&(D.f7[:,j]>0)&(D.f3[:,j]>0))]; ok=(c[u]-c[np.maximum(u-2880,0)])>0      # could still be held
    Q+=[(s,d) for d in sorted(set(p.index[ok].strftime("%Y-%m-%d"))) if (s,d) not in have]
print(mode,"to fetch",len(Q),flush=True)
def one(r):
    b="https://data.binance.vision/data/"; s,day=r; x=sp[s]; m=1.0
    if s!=x: m=1e6 if s.startswith(("1000000","1M")) else 1e3
    p,q=(kl(f"{b}{k}/daily/klines/{z}/1m/{z}-1m-{day}.zip") for k,z in (("futures/um",s),("spot",x)))
    if not isinstance(p,pd.DataFrame) or not isinstance(q,pd.DataFrame): return None
    i=pd.date_range(day,periods=1440,freq="1min",tz="UTC"); p,q=(z.set_index("t")[list("ohlcq")].reindex(i) for z in (p,q))
    p[~(p.q>0)]=np.nan; q[~(q.q>0)]=np.nan
    o=pd.DataFrame({**{"p"+c:p[c] for c in "ohlcq"},**{"s"+c:q[c]*(1 if c=="q" else m) for c in "ohlcq"}}).astype("float32").rename_axis("t").reset_index(); o["sym"]=s
    return o
n=len(list((bt.H/"cache").glob(f"{mode}_x1mb*")))
for i in range(0,min(len(Q),int(sys.argv[2])),300):
    with ThreadPoolExecutor(10) as ex: R=[r for r in ex.map(one,Q[i:i+300]) if r is not None]
    pd.concat(R,ignore_index=True).to_parquet(bt.H/f"cache/{mode}_x1mb{n+i//300:02d}.parquet",index=False); print(i+300,len(R),flush=True)
