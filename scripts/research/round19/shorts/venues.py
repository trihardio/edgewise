"""Which live crypto perps on MEXC, Gate, KuCoin, Hyperliquid, OKX were listed there first or only there. Writes data/v/plan.csv"""
import json,re
from base import *
V=HERE/"data/v"; J=lambda n: json.load(open(V/f"{n}.json"))
rows=[]
for x in J("mexc")["data"]:
    cp=" ".join(x.get("conceptPlate") or []).lower()
    if x["quoteCoin"]!="USDT" or any(k in cp for k in ("stock","commod","metal","forex","index","etf","tradfi","pre")): continue
    rows.append(("mexc",x["symbol"],x["baseCoin"],x["createTime"]/1000,x["takerFeeRate"]))
for x in J("gate"):
    if x.get("contract_type"): continue
    rows.append(("gate",x["name"],x["name"][:-5],x["create_time"],x["taker_fee_rate"]))
for x in J("kucoin")["data"]:
    if x["quoteCurrency"]!="USDT" or x.get("type")!="FFWCSX": continue
    rows.append(("kucoin",x["symbol"],x["baseCurrency"],x["firstOpenDate"]/1000,x["takerFeeRate"]))
for x in J("okx")["data"]:
    if not x["instId"].endswith("-USDT-SWAP") or x.get("instCategory")!="1": continue
    rows.append(("okx",x["instId"],x["instId"].split("-")[0],int(x["listTime"])/1000,.0005))
for x in J("hl")["universe"]: rows.append(("hl",x["name"],x["name"].lstrip("k"),np.nan,.00045))
t=pd.DataFrame(rows,columns="venue sym base t0 fee".split()); t["t0"]=pd.to_datetime(t.t0,unit="s",utc=True).dt.floor("D")
nb=lambda s: re.sub(r"^(1000000|10000|1000|1M)(?=\w)","",str(s).upper())
t["b"]=t.base.map(nb)
u=lib.universe(); u["b"]=[nb(s.removesuffix("USDT")) for s in u.symbol]; u["d"]=pd.to_datetime(u.first_traded_bar,utc=True,format="ISO8601")
own=u.groupby("b").d.min(); t["bb0"]=t.b.map(own); t["excl"]=t.bb0.isna(); t["lead"]=(t.bb0-t.t0).dt.days
t.to_csv(V/"plan.csv",index=False)
print(t.groupby("venue").agg(n=("b","size"),excl=("excl","sum"),lead7=("lead",lambda x:(x>=7).sum()),first=("t0","min"),last=("t0","max")).to_string())
e=t[t.excl|(t.lead>=7)]; f=e.sort_values("t0").drop_duplicates("b"); print("distinct coins",e.b.nunique(), f.venue.value_counts().to_dict(), f.t0.dt.year.value_counts().sort_index().to_dict())
print(t[t.venue=="mexc"][t.excl].sym.head(40).tolist())
