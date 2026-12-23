"""Majors with a paid spot leg: staked ETH and SOL (Binance WBETH, BNSOL) and coin-margined 1x shorts, against the plain pair. Always held, by year, % a year on all the money."""
import eng as E, numpy as np, pandas as pd, dl
V=E.R if hasattr(E,"R") else dl.R/"round17/venue/data"
def kl(s):
    r,t=[],1577836800000
    while True:
        z=dl.js(f"https://data-api.binance.vision/api/v3/klines?symbol={s}&interval=1d&startTime={t}&limit=1000"); r+=z
        if len(z)<1000: break
        t=z[-1][0]+1
    return pd.Series([float(x[1]) for x in r],index=pd.to_datetime([x[0] for x in r],unit="ms",utc=True))
f=dl.D/"lst.parquet"
if not f.exists(): pd.DataFrame({s:kl(s) for s in ("WBETHUSDT","BNSOLUSDT","ETHUSDT","SOLUSDT")}).to_parquet(f)
S=pd.read_parquet(f); y=lambda x:{int(a):round(float(b),1) for a,b in (x.groupby(x.index.year).mean()*36500).items() if b==b}
for c,l in (("ETH","WBETHUSDT"),("SOL","BNSOLUSDT")):
    r=S[l].pct_change().shift(-1); 
    stk=(np.log(S[l]/S[c+"USDT"])).diff(); print(c,"staking gain %/yr",y(stk[S[l].notna()]), "worst day of the ratio %",round(float(stk.min()*100),2))
    for v in ("bn","by","hl"):
        p=E.P(v,"o")[c]; g=r-p.pct_change().shift(-1)*(p/S[l]).where(lambda z:z<0,1)+E.P(v,"f")[c]; g=g.dropna()
        print("  staked",c,"short",v,"on capital 1.33:",y(g/(4/3)),"worst day",round(float(g.min()*100),2))
P=dl.R/"round17/venue/data"
import panel
for c in ("BTC","ETH","SOL","XRP","ADA","LINK","BNB","DOT","LTC","BCH"):
    fr=panel.paid(pd.read_parquet(P/f"cm_perp_fund/{c}USD_PERP.parquet").rate); u=E.P("bn","f")[c]
    print(c,"coin-margined funding",y(fr),"| USDT /1.33",y(u/(4/3)))
