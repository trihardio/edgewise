"""Independent checks of the other-spot book's inputs: Gate against Bybit and KuCoin opens; Binance funding against its live API."""
import eng as E, numpy as np, pandas as pd, dl
t=pd.read_parquet("data/trades_r8.parquet"); t=t[(t.b>="2025")&~t.L.str.startswith("spot")]
for a,b in (("gs","bs"),("gs","ks")):
    o1,o2=E.P(a,"o"),E.P(b,"o"); q=E.P(a,"q")>=5e5; cs=o1.columns.intersection(o2.columns); g=(o1[cs]/o2[cs]-1).where(q[cs]).stack()
    print(a,b,"coins",len(cs),"days",len(g),"abs gap median/95/99/99.9 bps",(g.abs().quantile([.5,.95,.99,.999])*1e4).round(1).tolist())
top=t.groupby("coin").pnl.sum().nlargest(14).index
print("coin: summed funding % per trade in our panel against the exchange's API")
for c in top:
    for r in t[(t.coin==c)&t.pair.str.endswith("bn")].itertuples():
        for s in (c,"1000"+c,"1000000"+c):
            rows,a=[],int(r.a.timestamp()*1000)+60000
            while True:
                z=dl.js(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={s}USDT&startTime={a}&endTime={int(r.b.timestamp()*1000)+60000}&limit=1000") or []
                rows+=z
                if len(z)<1000: break
                a=z[-1]["fundingTime"]+1
            if rows: break
        api=sum(float(x["fundingRate"]) for x in rows)
        print(r.pair,r.a.date(),r.days,"d panel",round(r.fund*100,2),"api",round(api*100,2),"stamps",len(rows),"net",round(r.net*100,2),flush=True)
