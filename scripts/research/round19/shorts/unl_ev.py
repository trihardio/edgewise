"""Token unlock events from the DefiLlama emissions files -> perp key, day, size (share of supply already unlocked), kind."""
import json,glob,re
from base import *
cg={}
for p in glob.glob(str(R/"round17/listing/data/coingecko/*.json")):
    for x in json.load(open(p)):
        if isinstance(x,dict) and x.get("current_price"): cg[x["id"]]=(x["symbol"].upper(),x["current_price"],x.get("fully_diluted_valuation"),x.get("market_cap"))
P,u=load(("close",)); last=P["close"].ffill(limit=40).iloc[-1]
nb=lambda s: re.sub(r"^(1000000|10000|1000|1M)(?=\w)","",s); by={}
for k in P["close"]: by.setdefault(nb(k.split(":")[1].removesuffix("USDT")),[]).append(k)
rows=[];st=[0]*5;SUP={}
for f in sorted(glob.glob(str(ROOT/"data/cache/defillama_emissions/*.json"))):
    d=json.load(open(f))
    if not isinstance(d,dict): continue
    g=d.get("gecko_id")
    if g not in cg: st[0]+=1; continue
    sy,px,_,_=cg[g]; ks=by.get(sy,[]); 
    if not ks: st[1]+=1; continue
    k=ks[0]; mult={"1000000":1e6,"1M":1e6,"1000":1e3,"10000":1e4}.get(re.match(r"^(1000000|10000|1000|1M)?",k.split(":")[1]).group(0),1)
    if pd.notna(last[k]) and not .4<last[k]/mult/px<2.5: st[2]+=1; continue
    dd=d["documentedData"]["data"] if d.get("documentedData") else []
    S=None
    for lab in dd:
        s=pd.Series({x["timestamp"]//86400:float(x["unlocked"]) for x in lab["data"]}); S=s if S is None else S.add(s,fill_value=0)
        # note: labels share one daily grid
    if S is None or len(S)<50: st[3]+=1; continue
    S=S.sort_index(); inc=S.diff(); rel=inc/S.shift(1); bg=inc.rolling(30,min_periods=5).median().shift(1).fillna(0)
    ex=(inc-bg)/S.shift(1)
    mx=float(S.iloc[-1])
    for t in ex.index[(ex>=.005)&(S.shift(1)>0)]:
        rows.append((k,pd.Timestamp(int(t),unit="D"),ex[t],inc[t]/mx,S[t]/mx,g))
    # smooth inflation series for later: 30-day forward unlock share
    q=pd.Series(S.to_numpy(),pd.to_datetime(S.index.to_numpy(int),unit='D',utc=True)); SUP[k]=q[~q.index.duplicated()]['2019-06':'2027-12']; st[4]+=1
E=pd.DataFrame(rows,columns="key day cliff share_max unlocked gid".split()); E.to_csv(HERE/"out/unlock_events.csv",index=False)
print(st,len(E),E.key.nunique(),E.day.dt.year.value_counts().sort_index().to_dict()); print(E.cliff.describe().round(3).to_dict())

pd.DataFrame(SUP).astype(float).to_parquet(HERE/"data/supply.parquet")
