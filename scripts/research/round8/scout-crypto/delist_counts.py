"""Binance USDT perps: first/last monthly 1d file on data.binance.vision for futures and spot (S3 listing, public).
Design-window statistics only (< 2024-07). Threaded, 8 workers."""
import urllib.request, urllib.parse, re, json, collections, datetime as dt
from concurrent.futures import ThreadPoolExecutor
UA={"User-Agent":"edgewise-research-scout/1.0"}
B="https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
S="/private/tmp/claude-501/s/262340811227/scratchpad/"
ex=json.load(open(S+"exinfo.json"))["binance"]; v=json.load(open(S+"vision_syms.json"))
exm={s["symbol"]:s for s in ex}
def months(kind,s):
    p=urllib.parse.quote(f"data/{kind}/monthly/klines/{s}/1d/")
    for i in range(3):
        try:
            x=urllib.request.urlopen(urllib.request.Request(f"{B}?prefix={p}",headers=UA),timeout=40).read().decode()
            ks=re.findall(r"-1d-(\d{4}-\d{2})\.zip<",x); return (min(ks),max(ks),len(ks)) if ks else None
        except Exception: pass
    return None
syms=v["vision_usdt"]
with ThreadPoolExecutor(8) as p:
    fut=list(p.map(lambda s: months("futures/um",s),syms))
    spot=list(p.map(lambda s: months("spot",s),syms))
vm={s:f for s,f in zip(syms,fut) if f}; sp={s:f for s,f in zip(syms,spot) if f}
json.dump(vm,open(S+"vision_months.json","w")); json.dump(sp,open(S+"vision_spot_months.json","w"))
CUT=int(dt.datetime(2024,7,1,tzinfo=dt.timezone.utc).timestamp()*1000)
dl=collections.Counter(); n=0
for s,(a,b,c) in vm.items():
    e=exm.get(s,{}); last=b
    if e.get("status")=="SETTLING" and e.get("delivery") and e["delivery"]<CUT: last=dt.datetime.fromtimestamp(e["delivery"]/1000,dt.timezone.utc).strftime("%Y-%m")
    if (s not in exm or e.get("status")=="SETTLING") and last<"2024-07": dl[last[:4]]+=1; n+=1
print("perp symbols with futures data",len(vm),"spot data",len(sp))
print("design-window delisted perps (last month < 2024-07):",n,dict(sorted(dl.items())))
first=collections.Counter(a[:4] for s,(a,b,c) in vm.items() if a<"2024-07")
print("perps first month < 2024-07 by year:",dict(sorted(first.items())),"total",sum(first.values()))
pf=collections.Counter(); sf=collections.Counter()
for s,(a,b,c) in vm.items():
    if a<"2022-01" or a>="2024-07": continue
    y=a[:4]
    if s in sp and sp[s][0]<a[:7]: sf[y]+=1   # spot listed in an earlier month than the perp
    else: pf[y]+=1                              # perp-first or same month or no spot pair
print("2022-01..2024-06 perp onboards: spot-first",dict(sorted(sf.items())),"| perp-first/same-month/no-spot",dict(sorted(pf.items())))
