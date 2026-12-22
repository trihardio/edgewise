"""Risk layer on v2 + trend: BTC hedge, volatility target, sleeve mix, loss brakes. Then what leverage does to it."""
from core import *
P=Panel(); T=pd.read_parquet(HERE/'data/T_v2.parquet').astype(float); Q=pd.read_parquet(HERE/'data/T_trend.parquet').astype(float); S0="2022"
r=P.ret.fillna(0).to_numpy(); BTC=P.cols.index('binance:BTCUSDT')
def exante(X,win=60,mkt=None):
    """volatility and BTC beta of today's targets over the last `win` days (days fully known at the decision)."""
    W=X.to_numpy(); c=P.c.pct_change(fill_method=None).fillna(0).to_numpy(); v=np.zeros(len(W)); b=np.zeros(len(W))
    for t in range(win,len(W)):
        ix=np.nonzero(W[t])[0]
        if len(ix)==0: continue
        R=c[t-win+1:t+1]; p=R[:,ix]@W[t,ix]; m=R[:,BTC]; v[t]=p.std()*365**.5; b[t]=np.cov(p,m)[0,1]/m.var()
    return pd.Series(v,P.idx),pd.Series(b,P.idx)
v,b=exante(T); print('ex-ante vol v2',v['2022':].describe()[['min','50%','max']].round(3).tolist(),'btc beta by yr',b.groupby(b.index.year).mean().round(3).tolist())
def show(n,X): 
    x=pnl(P,X); line(n,x,'a11',S0); return x
show('v2',T); H=T.copy(); H.iloc[:,BTC]-=b.to_numpy(); show('v2 BTC-hedged',H); H2=T.copy(); H2.iloc[:,BTC]-=.5*b.to_numpy(); show('v2 half hedge',H2)
A=T+Q; x=show('v2+trend',A); show('hedged+trend',H+Q)
for k in (.5,2): show(f'v2+{k}trend',T+k*Q)
va,_=exante(A); xa=pnl(P,A)
real=xa.rolling(60).std()*365**.5
for tg in (.15,):
    show('vol target ex-ante 60d',A.mul((tg/va.clip(lower=.05)).clip(upper=3).ewm(span=5).mean(),axis=0))
    show('vol target realised 60d',A.mul((tg/real.clip(lower=.05)).clip(upper=3),axis=0))
    show('min of both',A.mul((tg/pd.concat([va,real],axis=1).max(axis=1).clip(lower=.05)).clip(upper=3),axis=0))
eq=(1+xa).cumprod(); dd=1-eq/eq.cummax()
show('half size when dd>8%',A.mul(np.where(dd>.08,.5,1),axis=0)); show('book momentum: half if 30d<0',A.mul(np.where(xa.rolling(30).sum()<0,.5,1),axis=0))
xb=pnl(P,T); sc=lambda s:(.10/(s.rolling(90,min_periods=60).std()*365**.5)).clip(upper=3).fillna(0)
E1=T.mul(sc(xb),axis=0)+Q.mul(sc(pnl(P,Q)).mul(.6),axis=0); show('risk parity 1:0.6',E1)
