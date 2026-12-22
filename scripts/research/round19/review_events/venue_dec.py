"""December 2026 (4h bars, public funding): own check of the listing fade on days the lab says it had not read."""
import json, time, requests
from venue import *
J4={}; DEC=R/"scripts/research/round19/rescue_crypto/data/dec"
def bar(s):
    if s not in J4:
        f=DEC/f"{s}.json"; a=json.load(open(f)) if f.exists() else []
        d=pd.DataFrame(a).iloc[:,[0,1,2,7]].astype(float) if len(a) else None
        if d is not None: d.columns=["t","o","h","q"]; d.index=pd.to_datetime(d.t.astype("int64"),unit="ms")
        J4[s]=d
    return J4[s]
def fund(s,a,b):
    r=requests.get("https://fapi.binance.com/fapi/v1/fundingRate",params=dict(symbol=s,startTime=int(a.timestamp()*1000),endTime=int(b.timestamp()*1000),limit=1000),timeout=20); time.sleep(.2)
    return sum(float(x["fundingRate"]) for x in r.json()) if r.status_code==200 else np.nan
pr=pd.read_parquet(P/"pit_rank.parquet"); hm=pr[(pr.exchange=="binance")&(pr.month=="2026-12-01")&pr["rank"].between(41,100)].symbol
v=pd.read_csv(R/"scripts/research/round19/events/data/venue_first.csv",parse_dates=["first"]); v=v[v["first"]>="2026-11-28"]; out=[]
for ven,c,f in v.itertuples(index=False):
    t=f.normalize()+pd.Timedelta(days=2 if ven=="bithumb" else 1)
    for s in B2S.get(c,[]):
        b=bar(s)
        if b is None or t<pd.Timestamp("2026-12-01") or t not in b.index or (t-b.index[0]).days<21 or b.q[(b.index<t)&(b.index>=t-pd.Timedelta(days=3))].sum()<3e6: continue
        rec=[ven,s,str(t)[:10]]
        for H in (3,14):
            e=min(t+pd.Timedelta(days=H),b.index[-1]); w=b[(b.index>=t)&(b.index<=e)]; p0=w.o.iloc[0]; hit=w.index[:-1][w.h.iloc[:-1]>=1.3*p0]; x=w.o.iloc[-1]/p0; te=e
            if len(hit): te=hit[0]+pd.Timedelta(hours=4); x=1.313
            hg=[]
            for m in hm:
                z=bar(m)
                if z is not None and t in z.index and te in z.index: hg.append(z.o[te]/z.o[t]-1)
            fu_=fund(s,t+pd.Timedelta(minutes=1),te+pd.Timedelta(minutes=1)); rec+=[round(100*(1-x),1),round(100*fu_,1),round(100*np.mean(hg),1),round(100*(1-x+fu_+np.mean(hg)-.005-.0003*H),1),"open" if e<t+pd.Timedelta(days=H) and not len(hit) else "done"]
        out.append(rec)
d=pd.DataFrame(out,columns="ven sym t s3 f3 h3 net3 st3 s14 f14 h14 net14 st14".split()); print(d.to_string(index=False)); u=d[d.ven!="coinbase"]; print("UB 3d mean",u.net3.mean().round(2),"UBC 14d mean",d.net14.mean().round(2),"without best",d.net14.sort_values()[:-1].mean().round(2))
