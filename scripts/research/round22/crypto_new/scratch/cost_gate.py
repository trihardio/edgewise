import json,time,urllib.request,numpy as np,pandas as pd
from pathlib import Path
D=Path(__file__).resolve().parents[1]/"data"; H={"User-Agent":"paper-research-reader"}; g=lambda q: json.load(urllib.request.urlopen(urllib.request.Request("https://api.gateio.ws/api/v4/futures/usdt/"+q,headers=H),timeout=40))
s=pd.read_parquet(D/"gate_names.parquet"); s=s[~s.in_panel&(s.contract_type=="")]; t={x["contract"]:x for x in g("tickers")}; r=[]
for a in s.itertuples():
    c=a.id; m=float(a.quanto_multiplier); b=g(f"order_book?contract={c}&limit=100&with_id=false"); f=lambda side:[(float(x["p"]),float(x["s"])*m*float(x["p"])) for x in b[side]]; A,B=f("asks"),f("bids")
    if not A or not B: continue
    mid=(A[0][0]+B[0][0])/2
    def cost(bk,usd):
        left=usd;q=0
        for p,v in bk:
            k=min(left,v); q+=k/p; left-=k
            if left<=0: break
        return abs((usd-left)/q/mid-1)*1e4 if left<=0 else np.nan
    r.append((c,float(t[c]["volume_24h_quote"]),*(np.mean([cost(A,u),cost(B,u)]) for u in (500,2000,5000)))); time.sleep(.15)
d=pd.DataFrame(r,columns="c vol c500 c2000 c5000".split()); d["bin"]=pd.cut(d.vol,[0,1e5,3e5,1e6,1e7,1e12]); print(len(d)); print(d.groupby("bin",observed=False)[["c500","c2000","c5000"]].agg(["median","max","count"]).round(0).to_string())
