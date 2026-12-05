"""DESIGN WINDOW ONLY (< 2024-07-01). Descriptive funding stats on Binance/Bybit to size carry. No strategy, no price returns."""
import urllib.request, json, datetime as dt, time, collections, statistics as st, sys
UA={"User-Agent":"edgewise-research-scout/1.0"}
CUT=int(dt.datetime(2024,7,1,tzinfo=dt.timezone.utc).timestamp()*1000)
def ts(s): return int(dt.datetime.fromisoformat(s).replace(tzinfo=dt.timezone.utc).timestamp()*1000)
def get(u):
    for i in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30))
        except Exception as e: time.sleep(1.5)
    return None
def binance_funding(sym):
    out=[]; start=ts("2019-09-01")
    while start<CUT:
        r=get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={sym}&startTime={start}&endTime={CUT-1}&limit=1000")
        if not r: break
        out+= [(x["fundingTime"],float(x["fundingRate"])) for x in r if x["fundingTime"]<CUT]
        if len(r)<1000: break
        start=r[-1]["fundingTime"]+1; time.sleep(0.25)
    return out
def bybit_funding(sym):
    out=[]; start=ts("2020-04-01")
    while start<CUT:
        end=min(start+190*8*3600*1000,CUT-1)
        r=get(f"https://api.bybit.com/v5/market/funding/history?category=linear&symbol={sym}&startTime={start}&endTime={end}&limit=200")
        if r and r.get("result",{}).get("list"):
            out+=[(int(x["fundingRateTimestamp"]),float(x["fundingRate"])) for x in r["result"]["list"]]
        start=end+1; time.sleep(0.25)
    return sorted(set(out))
res={}
for s in ["BTCUSDT","ETHUSDT","SOLUSDT","BNBUSDT","XRPUSDT","DOGEUSDT","ADAUSDT","LINKUSDT","AVAXUSDT","DOTUSDT","LTCUSDT","MATICUSDT"]:
    f=binance_funding(s)
    if not f: print(s,"none"); continue
    by=collections.defaultdict(list)
    for t,v in f: by[dt.datetime.fromtimestamp(t/1000,dt.timezone.utc).year].append(v)
    res[s]={y:{"n":len(v),"ann_pct":round(sum(v)/len(v)*3*365*100,2) if len(v)>100 else None,"share_pos":round(sum(1 for x in v if x>0)/len(v),3)} for y,v in by.items()}
    print(s,len(f),dt.datetime.fromtimestamp(f[0][0]/1000,dt.timezone.utc).date(),{y:(r["ann_pct"],r["share_pos"]) for y,r in sorted(res[s].items())},flush=True)
# cross-exchange spread BTC/ETH/SOL/DOGE: Binance vs Bybit funding, same 8h slot
for s in ["BTCUSDT","ETHUSDT","DOGEUSDT"]:
    b=dict(binance_funding(s)); y=dict(bybit_funding(s))
    common=sorted(set(b)&{k for k in y})
    # align by exact timestamp (both 00/08/16 UTC) ; rounding to nearest second
    bb={k//1000//60:v for k,v in b.items()}; yy={k//1000//60:v for k,v in y.items()}
    common=sorted(set(bb)&set(yy)); d=[bb[k]-yy[k] for k in common]
    if d: print(s,"bybit n",len(y),"common slots",len(common),"mean |spread| per 8h %.5f%% ; abs-spread annualised %.2f%% ; mean signed %.4f%%/yr"%(st.mean(abs(x) for x in d)*100,st.mean(abs(x) for x in d)*3*365*100,st.mean(d)*3*365*100),flush=True)
json.dump(res,open("data/results/research/round8/scout-crypto/carry_funding_by_year.json","w"),indent=1)
