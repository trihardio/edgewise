"""Where is funding still paid: majors by venue, and coins without a Binance spot market."""
import eng as E, numpy as np, pandas as pd
V=["bn","by","hl"]; y=E.IDX.year
print("mean funding %/yr"); 
rows={}
for c in ("BTC","ETH","SOL","HYPE","XRP","DOGE","BNB"):
    for v in V:
        f=E.P(v,"f")
        if c in f: rows[c,v]=(f[c].groupby(y).mean()*36500).round(1)
print(pd.DataFrame(rows).T.iloc[:,2:].to_string())
sp=set(E.P("spot","o").columns)
for v in V:
    f,q=E.P(v,"f"),E.P(v,"q"); no=[c for c in f if c not in sp]
    liq=(q.rolling(30,min_periods=15).median().shift(1)>=5e6)&f.notna()
    m7=np.minimum(f.rolling(7,min_periods=6).mean(),f.rolling(3).mean()).shift(1).where(liq)
    fw=f[::-1].rolling(20,min_periods=10).mean()[::-1]
    for lab,cs in (("no spot",no),("spot",[c for c in f if c in sp])):
        o=[]
        for Y in range(2022,2027):
            a=m7.loc[str(Y),cs]*1e4; b=fw.loc[str(Y),cs]*1e4
            s=a>5; big=a>10
            o.append((Y,len([c for c in cs if liq.loc[str(Y),c].any()]),int(s.sum().sum()),round(float(b.where(s).stack().mean()),1),int(big.sum().sum()),round(float(b.where(big).stack().mean()),1),int((s.any(axis=1)).sum())))
        print(v,lab,"(year, coins liquid, coin-days min(m3,m7)>5bps, next-20d mean bps, days>10bps, next-20d, days with any>5)",o)
