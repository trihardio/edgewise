import urllib.request, json, urllib.error
UA={"User-Agent":"edgewise-research-scout/1.0"}
def get(u):
    try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60))
    except urllib.error.HTTPError as e: return {"ERR":e.code,"b":e.read()[:200].decode()}
B="https://community-api.coinmetrics.io/v4/timeseries/asset-metrics"
for assets in ["btc","eth","usdt","sol","arb","doge"]:
    for m in ["FlowInExUSD","SplyCur","CapMVRVCur"]:
        r=get(f"{B}?assets={assets}&metrics={m}&frequency=1d&start_time=2021-01-01&end_time=2021-03-01&page_size=100")
        d=r.get("data",[]) if "ERR" not in r else r
        print(assets,m,len(d) if isinstance(d,list) else d, (d[0] if isinstance(d,list) and d else "")) if not isinstance(d,list) or not d else print(assets,m,len(d),str(d[0])[:90])
