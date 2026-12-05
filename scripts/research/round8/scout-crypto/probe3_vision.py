"""List data.binance.vision futures/um prefixes (S3 listing, public) and compare with exchangeInfo symbols."""
import urllib.request, re, json, collections, datetime as dt, sys
UA={"User-Agent":"edgewise-research-scout/1.0"}
B="https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
def listing(prefix, delim="/"):
    out=[]; marker=""
    while True:
        u=f"{B}?delimiter={delim}&prefix={prefix}"+(f"&marker={marker}" if marker else "")
        x=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode()
        out+=re.findall(r"<Prefix>([^<]+)</Prefix>",x)[1:] if not marker else re.findall(r"<Prefix>([^<]+)</Prefix>",x)
        nm=re.search(r"<NextMarker>([^<]+)</NextMarker>",x)
        if "<IsTruncated>true" in x and nm: marker=nm.group(1)
        else: break
    return out
for cat in ["klines","premiumIndexKlines","fundingRate","metrics","bookTicker","liquidationSnapshot","indexPriceKlines","markPriceKlines"]:
    try:
        p=listing(f"data/futures/um/monthly/{cat}/")
        print(cat,"monthly symbols",len(p))
        if cat=="klines": syms=[x.split("/")[-2] for x in p]
    except Exception as e: print(cat,"ERR",str(e)[:100])
for cat in ["metrics","liquidationSnapshot"]:
    try:
        p=listing(f"data/futures/um/daily/{cat}/"); print(cat,"daily symbols",len(p))
    except Exception as e: print(cat,"ERR",str(e)[:100])
ex=json.load(open("/private/tmp/claude-501/s/262340811227/scratchpad/exinfo.json"))["binance"]
exs={s["symbol"] for s in ex}
usdt=[s for s in syms if s.endswith("USDT")]
gone=[s for s in usdt if s not in exs]
print("vision USDT klines symbols",len(usdt),"not in exchangeInfo",len(gone), gone[:12])
json.dump({"vision_usdt":usdt,"gone":gone},open("/private/tmp/claude-501/s/262340811227/scratchpad/vision_syms.json","w"))
# first/last monthly file for a delisted sample
for s in gone[:3]+["LUNAUSDT","FTTUSDT","OMGUSDT","WAVESUSDT"]:
    try:
        fl=listing(f"data/futures/um/monthly/klines/{s}/1d/","/")
        fl=[x for x in fl if x.endswith(".zip")] if fl else []
        x=urllib.request.urlopen(urllib.request.Request(f"{B}?prefix=data/futures/um/monthly/klines/{s}/1d/",headers=UA),timeout=30).read().decode()
        keys=re.findall(r"<Key>([^<]+\.zip)</Key>",x)
        print(s,len(keys),keys[0][-20:] if keys else None,keys[-1][-20:] if keys else None)
    except Exception as e: print(s,"ERR",str(e)[:80])
