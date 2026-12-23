"""Stock and commodity perps, always held: short on Hyperliquid (5.5% a year floor), long the same name on Binance; and Hyperliquid short against the real share."""
import json, glob, os, numpy as np, pandas as pd, dl, panel
R=dl.R/"round19/frontier/data"; AL={"SKHX":"SKHYNIX","SMSN":"SAMSUNG","GOLD":"XAU","SILVER":"XAG","BRENTOIL":"BZ","SP500":"SPY","XYZ100":"QQQ"}; out={}; sh={}
us=pd.read_parquet(R/"us_Close.parquet"); us.index=us.index.tz_localize("UTC")
for f in sorted(glob.glob(str(R/"hip3/*.json"))):
    n=os.path.basename(f)[4:-5]; j=json.load(open(f)); k=[x for x in j if "fund" in x.lower()]
    if n=="AAPL": print({a:(len(b),b[0]) for a,b in j.items()})
    d=pd.DataFrame(j["1d"]).iloc[:,:5].astype(float); o=pd.Series(d[1].to_numpy(),index=pd.to_datetime(d[0],unit="ms",utc=True))
    fr=j[k[0]]; fr=pd.Series([float(x["fundingRate"]) if isinstance(x,dict) else float(x[1]) for x in fr],index=pd.to_datetime([x["time"] if isinstance(x,dict) else x[0] for x in fr],unit="ms",utc=True)); fh=panel.paid(fr)
    p=R/f"tradfi/{AL.get(n,n)}USDT.parquet"
    if p.exists():
        b=pd.read_parquet(p); bo=b.o.resample("D").first(); fb=panel.paid(b.fund.dropna()); r=o.pct_change().shift(-1); q=bo.pct_change().shift(-1); out[n]=(q-r+fh-fb).dropna().clip(-.2,.2)
    out[n+"_f"]=fh
X=pd.DataFrame({k:v for k,v in out.items() if not k.endswith("_f")}); F=pd.DataFrame({k[:-2]:v for k,v in out.items() if k.endswith("_f")})
print("Hyperliquid funding %/yr by name",(F.mean()*36500).round(1).to_dict()); m=X.mean(axis=1); m=m[X.notna().sum(axis=1)>=5]
print("names",X.shape[1],"days",len(m),m.index[0].date(),m.index[-1].date(),"short HL, long Binance, a year % of coin value",round(m.mean()*36500,1),"on capital 0.67 less T-bill",round(m.mean()*36500/.667-3.9,1),"sharpe",round(m.mean()/m.std()*365**.5,2),"by month",(m.resample("ME").sum()*100).round(2).tolist()); print("by name %/yr",(X.mean()*36500).round(0).to_dict())
