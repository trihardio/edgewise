"""Spot-first vs perp-first Binance USDT perps onboarded 2022-01..2024-06 (design window). Retry spot lookup with 1000/1000000/1M prefix stripped."""
import json, re, urllib.request, urllib.parse, collections
from concurrent.futures import ThreadPoolExecutor
UA={"User-Agent":"edgewise-research-scout/1.0"}
B="https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
S="/private/tmp/claude-501/s/262340811227/scratchpad/"
vm=json.load(open(S+"vision_months.json")); sp=json.load(open(S+"vision_spot_months.json"))
cand=[s for s,(a,b,c) in vm.items() if "2022-01"<=a<"2024-07"]
def spot_first(s):
    if s in sp: return sp[s][0]
    base=re.sub(r"^(1000000|1000|1M)","",s[:-4]); alt=base+"USDT"
    if alt in sp: return sp[alt][0]
    p=urllib.parse.quote(f"data/spot/monthly/klines/{alt}/1d/")
    try:
        x=urllib.request.urlopen(urllib.request.Request(f"{B}?prefix={p}",headers=UA),timeout=40).read().decode()
        ks=re.findall(r"-1d-(\d{4}-\d{2})\.zip<",x); return min(ks) if ks else None
    except Exception: return "ERR"
with ThreadPoolExecutor(8) as p: res=list(p.map(spot_first,cand))
tab=collections.defaultdict(collections.Counter)
for s,sf in zip(cand,res):
    y=vm[s][0][:4]; pm=vm[s][0]
    k="no_spot_found" if sf is None else ("ERR" if sf=="ERR" else ("spot_first" if sf<pm else "same_month_or_perp_first"))
    tab[y][k]+=1
for y in sorted(tab): print(y,dict(tab[y]))
