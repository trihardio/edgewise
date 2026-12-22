"""Every spot and USDT-perp symbol folder in Binance's public archive -> cache/arch_{spot,um}.txt"""
import re, urllib.request, urllib.parse, bt
for nm, p in (("spot","data/spot/monthly/klines/"),("um","data/futures/um/monthly/klines/")):
    S,mk=[], ""
    while True:
        x=urllib.request.urlopen(f"https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix={p}&marker={urllib.parse.quote(mk)}",timeout=30).read().decode()
        S+=re.findall(rf"<Prefix>{p}([^/<]+)/</Prefix>",x); m=re.search(r"<NextMarker>([^<]+)</NextMarker>",x)
        if not m: break
        mk=m[1]
    (bt.H/f"cache/arch_{nm}.txt").write_text("\n".join(S)); print(nm,len(S))
