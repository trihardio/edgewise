"""How many one-day funding signals exist on OKX coins, and how many of them the lab's borrow file can even see."""
import pandas as pd, numpy as np, glob, os
D="scripts/research/round20/carry/data/"
IDX=pd.date_range("2019-12-01","2026-12-22",tz="UTC")
F={}
for f in glob.glob(D+"okx_fund/*.parquet"):
    d=pd.read_parquet(f); d=d[d.funding_time.astype("int64")>=1714000000000]
    if len(d): t=pd.to_datetime(d.funding_time.astype("int64"),unit="ms",utc=True); s=pd.Series(pd.to_numeric(d.funding_rate).to_numpy(),pd.DatetimeIndex(t)); s=s[~s.index.duplicated()]; F[os.path.basename(f)[:-8]]=s.groupby((s.index.round("min")-pd.Timedelta(minutes=1)).floor("D")).sum()
F=pd.DataFrame(F).reindex(IDX)["2024-05":]; print("funding columns",d.columns.tolist())
q=pd.read_csv(D+"okx_quota.csv"); print("quota file",q.shape,q.columns.tolist()); print(q.head(2).to_string())
bor={os.path.basename(f)[:-8]:pd.read_parquet(f) for f in glob.glob(D+"borrow/*.parquet")}; dec={os.path.basename(f)[:-8]:pd.read_parquet(f) for f in glob.glob(D+"okx_dec/*.parquet")}
x=bor["2Z"]; print("borrow/2Z",x.shape,x.index[0],x.index[-1],x.tail(2).to_string()); x=dec["2Z"]; print("okx_dec/2Z",x.shape,x.tail(2).to_string())
x=pd.read_parquet(D+"okx_h.parquet"); print("okx_h",x.shape,x.head(2).to_string())
qv=pd.concat({v:pd.read_parquet(D+f"p_{v}_q.parquet").rolling(30,min_periods=20).median().shift(1)["2024-05":] for v in("bn","by")}).groupby(level=1).max()
sq=pd.read_parquet(D+"p_spot_q.parquet").rolling(30,min_periods=20).median().shift(1)["2024-05":]
sg=(-F.shift(1))*5; hit=(sg>.0154)&(qv.reindex(columns=F.columns)>5e6)
hits=hit["2024-07":].sum(); hits=hits[hits>0]; none=set(open(D+"borrow_none.txt").read().split())
ccy=set(q.iloc[:,0].astype(str)); 
print("coins with a one-day signal",len(hits),"days",int(hits.sum()))
for n,s in dict(in80=set(bor),notlent_tested=none,rest_in_quota=(set(hits.index)&ccy)-set(bor),rest=set(hits.index)-set(bor)-none-ccy).items():
    h=hits[[c for c in hits.index if c in s]]; print(n,"coins",len(h),"signal days",int(h.sum()),h.sort_values(ascending=False).head(12).to_dict())
ok=0; tot=0
for c in bor:
    if c not in hits: continue
    t=bor[c].index
    for d in hit.index[hit[c]]:
        if d<pd.Timestamp("2024-07-01",tz="UTC"): continue
        tot+=1; ok+=bool(((t<d)&(t>=d-pd.Timedelta(days=3))).any())
print("signal days in the 80:",tot,"with a borrow rate seen in the 3 days before:",ok)
