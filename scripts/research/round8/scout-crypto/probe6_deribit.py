import urllib.request, json, datetime as dt
UA={"User-Agent":"edgewise-research-scout/1.0"}
def ts(s): return int(dt.datetime.fromisoformat(s).replace(tzinfo=dt.timezone.utc).timestamp()*1000)
def get(u): return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30))
for cur in ["BTC","ETH"]:
    r=get(f"https://www.deribit.com/api/v2/public/get_volatility_index_data?currency={cur}&start_timestamp={ts('2020-06-01')}&end_timestamp={ts('2021-06-01')}&resolution=86400")["result"]
    d=r["data"]; print(cur,"daily rows 2020-06..2021-06:",len(d), "first",dt.datetime.fromtimestamp(d[0][0]/1000,dt.timezone.utc).date() if d else None,"cols",len(d[0]) if d else None,"cont",r["continuation"])
    # full design span count: 2021-03..2024-06-30 (resolution 1D, paging via continuation)
    n=0; start=ts('2021-03-01'); end=ts('2024-06-30')
    while True:
        r=get(f"https://www.deribit.com/api/v2/public/get_volatility_index_data?currency={cur}&start_timestamp={start}&end_timestamp={end}&resolution=86400")["result"]
        n+=len(r["data"]); 
        if not r["continuation"]: break
        end=r["continuation"]
    print(cur,"design-span daily rows",n)
# live check only: latest 2 hourly rows count
r=get("https://www.deribit.com/api/v2/public/get_volatility_index_data?currency=BTC&start_timestamp=%d&end_timestamp=%d&resolution=3600"%(ts('2026-12-04'),ts('2026-12-06')))["result"]
print("live check rows (count only)",len(r["data"]))
