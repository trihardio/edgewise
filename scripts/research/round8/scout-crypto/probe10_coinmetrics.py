import urllib.request, json
UA={"User-Agent":"edgewise-research-scout/1.0"}
def get(u): return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60))
c=get("https://community-api.coinmetrics.io/v4/catalog/metrics")["data"]
print("metrics in catalog",len(c)); print(list(c[0].keys()))
names=[m["metric"] for m in c]
for key in ["SplyCur","SplyFF","FlowInExUSD","FlowOutExUSD","FlowNetExUSD","CapMrktFFUSD","VolFutures","FundingRate","OpenInterest","FeeTotUSD","SplyExpFut10yr","TxCnt","CapRealUSD","AdrActCnt","PriceUSD","CapMVRVCur","SOPR","ReferenceRate"]:
    m=[x for x in c if x["metric"]==key]
    if m:
        fr=[ (f["frequency"],f.get("min_time","")[:10]) for e in [m[0]] for f in (e.get("frequencies") or [])]
        print(key,"in catalog; freq",fr[:3], "assets sample", len(m[0].get("assets",[])) if "assets" in m[0] else "n/a")
    else: print(key,"absent")
a=get("https://community-api.coinmetrics.io/v4/catalog/assets")["data"]; print("assets",len(a))
