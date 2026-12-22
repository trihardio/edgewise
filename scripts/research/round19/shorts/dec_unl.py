"""Unlock jump short in December 2026: schedule file saved on 2026-12-05, bars fetched now. Entries from 5 December are truly forward."""
from infl2 import *; import dec2
days=pd.date_range("2026-11-25","2026-12-21",tz="UTC"); out=[]
f=(S.shift(-30)/S-1).where(S>0).reindex(days); f=f.loc[:,[c for c in f if c in L.o and L.live[c].iloc[-1]]]
c=[k for k in f if (f[k]>.1).any()]; print("coins",len(c)); z=int(pd.Timestamp("2026-11-01",tz="UTC").timestamp()*1000)
px={}
for k in c+["binance:BTCUSDT","binance:ETHUSDT","binance:SOLUSDT","binance:XRPUSDT","binance:BNBUSDT","binance:DOGEUSDT","binance:ADAUSDT","binance:LINKUSDT","binance:AVAXUSDT","binance:LTCUSDT","binance:DOTUSDT","binance:UNIUSDT","binance:AAVEUSDT","binance:NEARUSDT","binance:BCHUSDT","binance:XLMUSDT","binance:HBARUSDT","binance:TRXUSDT","binance:FILUSDT","binance:SUIUSDT"]:
    x=dec2.fetch(*k.split(":"),z)
    if x is None: continue
    d=pd.to_datetime((x[:,0]//24).astype(int),unit="D",utc=True); g=pd.DataFrame(x[:,1:],d,columns="o h l c q f".split()).groupby(level=0).agg(o=("o","first"),h=("h","max"),l=("l","min"),c=("c","last"),q=("q","sum"),f=("f","sum")); px[k]=g
o=pd.DataFrame({k:g.o for k,g in px.items()}); cc=pd.DataFrame({k:g.c for k,g in px.items()}); fr=pd.DataFrame({k:g.f for k,g in px.items()}); q=pd.DataFrame({k:g.q for k,g in px.items()})
v=pd.DataFrame({k:(np.log(g.h/g.l)/1.665).pow(2).rolling(14,min_periods=4).mean()**.5 for k,g in px.items()}).shift(1); qv=q.rolling(14,min_periods=4).median().shift(1)
net=cc/o-1-fr; est=list(px)[-20:]; ea=net[est].mean(axis=1); m0=cc.notna().all()
for thr in (.1,.15,.2,.3):
    for a in ("2026-12-01","2026-12-06"):
        fx=f.reindex(columns=c).reindex(net.index); m=(fx>thr)&(qv[c]>2e6); w=(.004/v[c].clip(lower=.04)).where(m).clip(upper=.1).fillna(0); W=w.rolling(3,min_periods=1).mean().loc[a:"2026-12-21"]
        r=-(W*net[c]).sum(axis=1)+W.sum(axis=1)*ea.reindex(W.index)-W.diff().abs().fillna(W.abs()).sum(axis=1)*(15e-4*2)
        h=(W>0).any(); print(thr,a,"coins",[k.split(":")[1] for k in W if h[k]],"gross %.2f"%W.sum(axis=1).mean(),"net %.2f%%"%(r.sum()*100),"coin moves",{k.split(":")[1]:round(((net[k].loc[a:]+1).prod()-1)*100) for k in W if h[k]},"alts %.1f%%"%(((1+ea[a:]).prod()-1)*100))
k="binance:ONDOUSDT"; print(pd.DataFrame({"f":f[k],"o":o[k],"c":cc[k],"q":q[k]/1e6,"net":net[k],"v":v[k],"W":W[k],"alt":ea}).loc["2026-12-10":].round(4).to_string())
