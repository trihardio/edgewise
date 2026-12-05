import urllib.request, urllib.error, json, datetime as dt
UA={"User-Agent":"edgewise-research-scout/1.0"}
def get(u):
    try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30))
    except urllib.error.HTTPError as e: return {"ERR":e.code}
    except Exception as e: return {"ERR":str(e)[:80]}
r=get("https://api.bybit.com/v5/announcements/index?locale=en-US&type=delistings&limit=50&page=1")
l=r.get("result",{}).get("list",[]) if "result" in r else r
print("bybit announcements delistings first page",len(l) if isinstance(l,list) else l, r.get("result",{}).get("total") if "result" in r else "")
if isinstance(l,list) and l: print(" newest",dt.datetime.fromtimestamp(l[0]["dateTimestamp"]/1000,dt.timezone.utc).date(), l[0]["title"][:80])
# oldest page
tot=r.get("result",{}).get("total",0) if "result" in r else 0
if tot:
    last=(tot+49)//50
    r2=get(f"https://api.bybit.com/v5/announcements/index?locale=en-US&type=delistings&limit=50&page={last}")
    l2=r2.get("result",{}).get("list",[]); 
    if l2: print(" oldest page last item",dt.datetime.fromtimestamp(l2[-1]["dateTimestamp"]/1000,dt.timezone.utc).date(), l2[-1]["title"][:80])
r=get("https://api.bybit.com/v5/announcements/index?locale=en-US&type=new_crypto&limit=50&page=1")
print("bybit new_crypto total", r.get("result",{}).get("total") if "result" in r else r)
r=get("https://api.bybit.com/v5/announcements/index?locale=en-US&tag=Derivatives&limit=5&page=1"); print("bybit derivatives-tag", (r.get("result",{}).get("total") if "result" in r else r))
# coinbase exchange products
r=get("https://api.exchange.coinbase.com/products"); print("coinbase products",len(r) if isinstance(r,list) else r)
r=get("https://api.exchange.coinbase.com/products/ARB-USD/candles?granularity=86400&start=2023-03-20T00:00:00Z&end=2023-04-10T00:00:00Z"); print("coinbase ARB candles 2023-03..04",len(r) if isinstance(r,list) else r)
# Bybit instruments preListing
b=get("https://api.bybit.com/v5/market/instruments-info?category=linear&status=PreLaunch&limit=1000"); l=b.get("result",{}).get("list",[]) if "result" in b else b
print("bybit PreLaunch",len(l) if isinstance(l,list) else l)
