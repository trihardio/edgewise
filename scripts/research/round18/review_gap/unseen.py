"""Which held coin-days could hide a -1.5% minute the premium filter skipped? Splits them by the day's lowest premium-index bar, samples each band, fetches 1m bars."""
import sys, numpy as np, pandas as pd, bt
from concurrent.futures import ThreadPoolExecutor
from fetch_spot import kl
y=pd.read_csv(bt.H/"cache/unseen_days.csv"); lo=[]
for s,g in y.groupby("sym"):
    p=pd.read_parquet(bt.H.parents[3]/f"data/cache/binance_vision/premium_1h/{s}.parquet",columns=["p_low"]).p_low
    m=p.groupby(p.index.strftime("%Y-%m-%d")).min(); lo.append(g.assign(lo=g.day.map(m)))
y=pd.concat(lo); y["band"]=pd.cut(y.lo,[-9,-.015,-.0125,-.01,-.0075,-.005,9]).astype(str)
print(y.band.value_counts(dropna=False).to_dict())
sp=dict(pd.read_csv(bt.H/"cache/sealed_syms.csv").to_numpy())
late=pd.DataFrame([(s,d) for s,d in y[["sym","day"]].to_numpy() if d>="2026-11-28"],columns=["sym","day"])
S=pd.concat([g.sample(min(len(g),{"(-0.015, -0.0125]":250,"(-0.0125, -0.01]":150}.get(b,60)),random_state=1) for b,g in y.groupby("band")]+[late.assign(band="late",lo=0)]).drop_duplicates(["sym","day"])
def one(r):
    b="https://data.binance.vision/data/"; s=r.sym; x=sp[s]; m={"1000":1e3}.get(s[:4],1.0) if s!=x else 1.0
    m=1e6 if s.startswith(("1000000","1M")) and s!=x else m
    p,q=(kl(f"{b}{k}/daily/klines/{z}/1m/{z}-1m-{r.day}.zip") for k,z in (("futures/um",s),("spot",x)))
    if not isinstance(p,pd.DataFrame) or not isinstance(q,pd.DataFrame): return None
    i=pd.date_range(r.day,periods=1440,freq="1min",tz="UTC"); p,q=(z.set_index("t")[list("ohlcq")].reindex(i) for z in (p,q))
    p[~(p.q>0)]=np.nan; q[~(q.q>0)]=np.nan
    o=pd.DataFrame({**{"p"+c:p[c] for c in "ohlcq"},**{"s"+c:q[c]*(1 if c=="q" else m) for c in "ohlcq"}}).astype("float32").rename_axis("t").reset_index(); o["sym"]=s
    return o
with ThreadPoolExecutor(8) as ex: R=list(ex.map(one,S.itertuples()))
S["got"]=[r is not None for r in R]
S["hit"]=[r is not None and bool((((r.pc/r.sc-1)<=-.015)&(r.pq>=5e3)&(r.sq>=5e3)).any()) for r in R]
pd.concat([r for r in R if r is not None],ignore_index=True).to_parquet(bt.H/"cache/sealed_x1m.parquet",index=False)
print(S.groupby("band").agg(n=("got","size"),got=("got","sum"),hit=("hit","sum")).to_string())
S.to_csv(bt.H/"cache/unseen_sample.csv",index=False)
