"""Hindsight fix: Bybit 1h bars + funding for the first 110 days of coins that were on Bybit 2+ days before Binance (the panel holds only their Binance bars)."""
import json,time,urllib.request
from base import *
O=HERE/"data/byb"; u=lib.universe(); b=u[(u.exchange=="binance")&u.use_series&(u.not_a_coin==False)].copy()
b["fb"]=pd.to_datetime(b.first_traded_bar,utc=True,format="ISO8601"); y=u[(u.exchange=="bybit")&u.listed_on_both].copy()
y["bl"]=pd.to_datetime(y.bybit_launch,utc=True,format="ISO8601",errors="coerce")
nm=y.set_index("symbol"); nm["bn"]=[r.rename_of_binance if isinstance(r.rename_of_binance,str) else s for s,r in nm.iterrows()]
nm["fb"]=nm.bn.map(b.set_index("symbol").fb); t=nm[(nm.fb-nm.bl).dt.days>=2]; t=t[t.bl>="2020-12-01"]
print(len(nm),len(t),t.bl.dt.year.value_counts().sort_index().to_dict(),flush=True)
def get(url):
    for i in range(6):
        try:
            with urllib.request.urlopen(url,timeout=30) as r: j=json.load(r)
            if j["retCode"]==0: return j["result"]["list"]
            err=OSError(j["retMsg"])
        except Exception as e: err=e
        time.sleep(3*(i+1))
    raise err
n=0
for s,r in t.iterrows():
    p=O/f"{s}.parquet"
    if p.exists(): n+=1; continue
    a=int(r.bl.timestamp()*1000)//3600000*3600000; z=min(a+110*86400000,1796083200000); B=[];F=[]
    for q in range(a,z,1000*3600000): B+=get(f"https://api.bybit.com/v5/market/kline?category=linear&symbol={s}&interval=60&start={q}&end={min(q+999*3600000,z)}&limit=1000"); time.sleep(.12)
    for q in range(a,z,8*86400000): F+=get(f"https://api.bybit.com/v5/market/funding/history?category=linear&symbol={s}&startTime={q}&endTime={min(q+8*86400000-1,z)}&limit=200"); time.sleep(.08)
    if len(B)<72: print("short",s,len(B),flush=True); continue
    d=pd.DataFrame(B).astype(float); d.columns="t open high low close vol qv".split(); d=d.drop_duplicates("t").sort_values("t"); d["hr"]=(d.t//3600000).astype(int)
    f=pd.DataFrame([(round(int(x["fundingRateTimestamp"])/3600000),float(x["fundingRate"])) for x in F],columns=["hr","r"]).drop_duplicates("hr"); d["fund"]=d.hr.map(f.set_index("hr").r).fillna(0); d["nf"]=len(f)
    d[["hr","open","high","low","close","qv","fund","nf"]].to_parquet(p); n+=1
print("done",n)
