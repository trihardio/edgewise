"""Fetch full Bybit announcement history (delistings + new_crypto) via the free public v5 endpoint; keep to scratch; report design-window counts."""
import urllib.request, json, time, datetime as dt, collections, re
UA={"User-Agent":"edgewise-research-scout/1.0"}
S="/private/tmp/claude-501/s/262340811227/scratchpad/"
def get(u):
    for i in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30))
        except Exception: time.sleep(1)
CUT=int(dt.datetime(2024,7,1,tzinfo=dt.timezone.utc).timestamp()*1000)
out={}
for typ in ["delistings","new_crypto"]:
    items=[]; p=1
    while True:
        r=get(f"https://api.bybit.com/v5/announcements/index?locale=en-US&type={typ}&limit=50&page={p}")
        l=r["result"]["list"]; items+=l
        if len(items)>=r["result"]["total"] or not l: break
        p+=1; time.sleep(0.3)
    out[typ]=items
json.dump(out,open(S+"bybit_ann.json","w"))
for typ,items in out.items():
    d=[x for x in items if x["dateTimestamp"]<CUT]
    by=collections.Counter(dt.datetime.fromtimestamp(x["dateTimestamp"]/1000,dt.timezone.utc).year for x in d)
    perp=[x for x in d if re.search(r"perpetual|usdt|contract|futures",x["title"],re.I)]
    print(typ,"total",len(items),"design-window",len(d),dict(sorted(by.items())),"perp/contract-titled",len(perp),"earliest",dt.datetime.fromtimestamp(min(x["dateTimestamp"] for x in items)/1000,dt.timezone.utc).date())
