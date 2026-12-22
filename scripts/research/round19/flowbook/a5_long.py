from a2_sets import *
S=sum(N[k].fillna(0) for k in ('tkM','fuM')).where(N['tk7'].notna())
T=book(P,S); W=T.shift(1).fillna(0); x=pnl_maker(P,T)
u=P.uni(80).shift(1,fill_value=False); alt=P.ret.where(u).mean(axis=1); BTC,ETH='binance:BTCUSDT','binance:ETHUSDT'
r=P.ret
def rp(n,y): return line(n,y,'a5',"2021-01-01")
rp('tkM+fuM maker',x)
X=pd.DataFrame({'x':x,'alt':alt,'btc':r[BTC]})['2021':]
import numpy.linalg as la
A=np.c_[np.ones(len(X)),X.alt,X.btc]; be=la.lstsq(A,X.x,rcond=None)[0]; print('beta alt,btc',be[1:].round(3),'alpha/yr',be[0]*365)
A=np.c_[np.ones(len(X)),X.alt.clip(lower=0),X.alt.clip(upper=0)]; print('up/down beta',la.lstsq(A,X.x,rcond=None)[0].round(4))
# ex-ante beta of the held book to alts from the last 60 days of the *current* weights
R=r.fillna(0).to_numpy(); Wn=W.to_numpy(); a=alt.fillna(0).to_numpy(); hb=np.zeros(len(W)); hbt=np.zeros(len(W)); bt=r[BTC].fillna(0).to_numpy()
for t in range(70,len(W)):
    pr=R[t-60:t]@Wn[t]; hb[t]=np.cov(pr,a[t-60:t])[0,1]/a[t-60:t].var(); hbt[t]=np.cov(pr,bt[t-60:t])[0,1]/bt[t-60:t].var()
hb=pd.Series(hb,W.index); hbt=pd.Series(hbt,W.index); print('ex-ante alt beta by yr',hb.groupby(hb.index.year).mean().round(3).tolist(),'btc',hbt.groupby(hbt.index.year).mean().round(3).tolist())
def with_hedge(h,sym=BTC):
    T2=T.copy(); T2[sym]=T2[sym]+h.shift(-1).fillna(0); return pnl_maker(P,T2)
rp('BTC hedge full',with_hedge(-hbt)); rp('BTC hedge half',with_hedge(-hbt*.5))
# scale legs so ex-ante alt beta is zero, gross kept
Lg,Sh=W.clip(lower=0),W.clip(upper=0)
def legbeta(M):
    M=M.to_numpy(); o=np.zeros(len(M))
    for t in range(70,len(M)):
        o[t]=np.cov(R[t-60:t]@M[t],a[t-60:t])[0,1]/a[t-60:t].var()
    return pd.Series(o,W.index).clip(.1,2)
bl,bs=legbeta(Lg),legbeta(-Sh); print('leg betas',bl['2021':].mean(),bs['2021':].mean())
kL,kS=2*bs/(bl+bs),2*bl/(bl+bs)
T3=(Lg.mul(kL,axis=0)+Sh.mul(kS,axis=0)).shift(-1).fillna(0); x3=pnl_maker(P,T3); rp('beta-neutral legs',x3)
# trend: equal-weight alt index, average sign of 3 lookbacks; tilt legs
ix=(1+alt.fillna(0)).cumprod(); 
for lbs in ((7,14,28),(28,60,120)):
    tr=sum(np.sign(ix/ix.shift(n)-1) for n in lbs)/3; tr=tr.shift(1).fillna(0)
    for k in (.25,.5):
        T4=(Lg.mul(1+k*tr,axis=0)+Sh.mul(1-k*tr,axis=0)).shift(-1).fillna(0); rp(f'tilt {lbs} {k}',pnl_maker(P,T4))
# trend on majors/top10 book, own sizing: long/flat and long/short, 20% vol target
c=P.c; 
def trend(coins,lbs,short,volt=.2):
    pos=0
    for s in coins:
        sg=sum(np.sign(c[s]/c[s].shift(n)-1) for n in lbs)/3
        if not short: sg=sg.clip(lower=0)
        v=c[s].pct_change().rolling(30).std()*365**.5
        pos=pos+0; T5[s]=(sg*(volt/v).clip(upper=1)/len(coins)).fillna(0)
for coins,nm in (([BTC,ETH],'BTC+ETH'),):
  for lbs in ((7,14,28),(28,60,120)):
    for sh in (0,1):
      T5=pd.DataFrame(0.,W.index,W.columns); trend(coins,lbs,sh); y=pnl(P,T5); rp(f'trend {nm} {lbs} short{sh} c{y["2021":].corr(x["2021":]):.2f}',y); rp('  + flow book',x+y)
pd.DataFrame({'x':x,'x3':x3}).to_parquet(HERE/'data/a5.parquet')
