"""Half-spread and cost to fill $250 / $2,500 now, from live order books of the last held coins. Writes out_spread.txt"""
import json, urllib.request, numpy as np, pandas as pd, bt
get=lambda u: json.load(urllib.request.urlopen(u,timeout=15))
sy=dict(pd.read_csv(bt.H/"cache/sealed_syms.csv").to_numpy()); tr=pd.read_csv(bt.H/"cache/sealed_base_trades.csv")
c=[s for s in tr[tr.out>="2026-07"].sym.unique()]
def slip(b,usd):                                            # selling and buying, average against mid
    mid=(float(b["bids"][0][0])+float(b["asks"][0][0]))/2; r=[]
    for side in ("bids","asks"):
        left,got=usd,0.0
        for p,q in b[side]:
            p,q=float(p),float(q); x=min(left,p*q); got+=x/p; left-=x
            if left<=0: break
        r.append(abs(usd/got/mid-1) if left<=0 else np.nan)
    return np.mean(r)*1e4
R=[]
for s in c:
    try: a=get(f"https://data-api.binance.vision/api/v3/depth?symbol={sy[s]}&limit=100"); b=get(f"https://fapi.binance.com/fapi/v1/depth?symbol={s}&limit=100"); R.append((s,slip(a,250),slip(b,250),slip(a,2500),slip(b,2500)))
    except Exception: pass
d=pd.DataFrame(R,columns=["sym","spot250","perp250","spot2500","perp2500"]).set_index("sym")
t=f"{pd.Timestamp.now('UTC'):%F %H:%M} UTC, {len(d)} coins held since July 2026, cost against mid in bp\n"+d.describe(percentiles=[.5,.75,.9]).round(1).loc[["mean","50%","75%","90%","max"]].to_string()
print(t); (bt.H/"out_spread.txt").write_text(t+"\n")
