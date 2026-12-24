"""How much the frozen settings matter, 2017-22 against 2023-26, and three sizings chosen each January from earlier years."""
import csv, json, warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from lib import G, D, ROOT, stats, by_year
from nb import P, path, pnl, sh
from system import M, OFF, WIN, chain
from book import USE
W=csv.writer(open("trials.csv","a",newline=""))
R,R2=pd.read_pickle(D/"streams.pkl"); R=R[:"2026-12-11"]
def two(n,r,log=1): print(f"{n:34s} {sh(r[:'2022']):5.2f} {sh(r['2023':]):5.2f}"); W.writerow(["sens",n,"",round(sh(r),3),log])
for t in ("NQ","ES"):
    p=P(G(t,None,"2026-12-12")); z=np.r_[np.nan,(p.x[:,-1]/p.Cp-1)[:-1]]/p.sig[:,-1]
    raw=R[f"{t}.plain"]
    for th in (-.5,-1,-1.5,-2,-2.5): two(f"{t} skip z<{th}",raw*(z>th))
    two(f"{t} skip |z|>1.5",raw*(np.abs(z)<1.5)); two(f"{t} skip z>1.5 only",raw*(z<1.5))
    for a,b in ((-9,-2),(-2,-1),(-1,0),(0,1),(1,9)): two(f"{t} only {a}<z<{b}",raw*((z>a)&(z<=b)))
    w=np.where(z>-1,1.,np.where(z>-1.5,.5,0.))
    for m in M: two(f"{t} width {m}",np.subtract(*pnl(p,np.mean([path(p,offset=o,mult=m,exit='vwap',last_entry=360) for o in OFF],0)))*w)
    for o in OFF: two(f"{t} start {o*5} min",np.subtract(*pnl(p,np.mean([path(p,offset=o,mult=m,exit='vwap',last_entry=360) for m in M],0)))*w)
    e16=np.r_[np.nan,p.fill[:-1,78]]*p.roll; ng=np.nan_to_num((p.O/e16-1)*p.g.after_full)-2*p.g.cost/p.O
    for m in WIN+(240,): two(f"{t} night after last {m} min",pd.Series(np.r_[False,(p.x[:,-1]<p.x[:,77-m//5])[:-1]]*ng,p.days))
base,_=chain(R,use=USE); print("CHAIN base",round(sh(base),2),round(sh(base["2023":]),2))
for k in ("band","fade","night","orb"): two(f"CHAIN without {k}",chain(R,use=[c for c in USE if not c.endswith(k)])[0])
v=pd.read_parquet(ROOT/"scripts/research/round21/index_options/data/panel.parquet",columns=["VIX"]).VIX; v.index=pd.DatetimeIndex(v.index).tz_localize(None).normalize()
v=v.reindex(R.index,method="ffill").shift(1); wv=(v.expanding(60).median()/v).clip(0,1.5).fillna(1)
news=json.load(open(ROOT/"data/cache/lit_amd/news_dates.json")); fo=pd.Series(~R.index.isin(pd.to_datetime(news["FOMC"])),R.index)
two("CHAIN sized by 1/VIX, cap 1.5",base*wv); day=[c for c in USE if not c.endswith("night")]
Rf=R.copy(); Rf[day]=Rf[day].mul(fo*1.0,axis=0); two("CHAIN no day trades on Fed days",chain(Rf,use=USE)[0])
S={"flat":base,"1/VIX":base*wv}; pick=[]
for y in range(2021,2027): b=max(S,key=lambda k:sh(S[k][:f"{y-1}"])); pick.append((y,b))
print("CHAIN January pick of sizing",pick); two("CHAIN with that pick",pd.concat([base["2020"]]+[S[b][str(y)] for y,b in pick]))
