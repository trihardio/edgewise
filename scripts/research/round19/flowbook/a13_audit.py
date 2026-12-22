"""Try to break it: lookahead, luck, lucky days and coins, cost to 4x, delay, and the simple alternatives at equal risk."""
from core import *; from v2 import book_v2, trend, SETS
import sys
P=Panel(); G=Sig(P); T=pd.read_parquet(HERE/'data/T_v2.parquet').astype(float); Q=pd.read_parquet(HERE/'data/T_trend.parquet').astype(float); Tb=pd.read_parquet(HERE/'data/T_blind_t2.parquet').astype(float); S0="2022"
A=band(P,vol_target(P,T+Q),.002); B=band(P,vol_target(P,Tb+Q),.002)
mode=sys.argv[1]
if mode=='causal':
    # raw facts are rebuilt from bars that stop at the test day, then the whole chain
    import feats, core
    full=vol_target(P,T+Q)
    for d in ('2022-03-17','2023-08-09','2024-11-05','2026-05-20'):
        p=Panel(end=pd.Timestamp(d,tz='UTC')); F=feats.facts(p); s=Sig.__new__(Sig); s.P,s.R,s.c=p,{k:F[k].to_numpy(np.float32) for k in core.KEEP},{}
        X=vol_target(p,book_v2(p,s)+trend(p)); l=X.index[-1]; print(d,'last row',l.date(),'names',int((X.loc[l].abs()>1e-9).sum()),'largest gap',float((X.loc[l]-full.loc[l]).abs().max()))
if mode=='break':
    for nm,X in (('v2',A),('blind',B)):
        x=pnl(P,X); line(nm+' final',x,'a13',S0)
        for k in (2,3,4): line(f'  cost {k}x',pnl(P,X,k),'a13',S0)
        for l in (2,4): line(f'  {l-1} days late',pnl(P,X,lag=l),'a13',S0)
        x=x[S0:]; print('  t-stat',round(x.mean()/x.std()*len(x)**.5,2),'worst days',x.nsmallest(4).mul(100).round(1).to_dict()); line('  without best 10 days',x.drop(x.nlargest(10).index)); 
        yb=x.groupby(x.index.year).sum().idxmax(); line(f'  without best year {yb}',x[x.index.year!=yb])
        c=(X.shift(1)*P.net)[S0:].sum().sort_values(ascending=False); print('  best coins',{k.split(':')[1]:round(v*100,1) for k,v in c.head(5).items()},'worst',{k.split(':')[1]:round(v*100,1) for k,v in c.tail(3).items()},'total',round(c.sum()*100))
        line('  without best 10 coins',pnl(P,X.drop(columns=c.index[:10]).reindex(columns=X.columns).fillna(0)),None,S0)
        W=X.shift(1).fillna(0); line('  price only (no funding)',pd.Series((W*P.ret.fillna(0)).sum(axis=1)-((W*P.net).sum(axis=1)-x.reindex(W.index)),W.index)[S0:]); 
        alt=P.ret.where(P.uni(80).shift(1,fill_value=False)).mean(axis=1)[S0:]; m=pd.DataFrame({'x':x,'a':alt}).resample('ME').sum(); print('  month when alts rise/fall',m.x[m.a>0].mean().round(4),m.x[m.a<=0].mean().round(4),'corr live',round(x.corr(pnl(P,pd.read_parquet(HERE/'data/base_T.parquet'))[S0:]),2))
    btc=P.net['binance:BTCUSDT']; v=btc.rolling(60).std().shift(1)*365**.5; line('BTC held at 15% vol',btc*(.15/v).clip(upper=3),None,S0)
if mode=='luck':
    rng=np.random.default_rng(3); sr=[]; n=len(P.idx); real=g(pnl(P,T)[S0:]); U=P.uni(150)&P.taker.notna()
    _,tr=pnl(P,T,parts=True); tr=tr[S0:].mean()
    for i in range(150):
        rho=.93; z=np.zeros((n,len(P.cols)),np.float32); e=rng.standard_normal(z.shape,np.float32); z[0]=e[0]
        for t in range(1,n): z[t]=rho*z[t-1]+(1-rho**2)**.5*e[t]
        S=pd.DataFrame(z,P.idx,P.cols).where(U)
        X=book_v2.__globals__['hold'](sum(fifths(P,S.where(P.uni(t)),q) for t in (40,80) for q in (.1,.2,.3))/6,10)
        x,tu=pnl(P,X,parts=True); sr.append((g(x[S0:]),g(pnl(P,X,0)[S0:]),tu[S0:].mean(),g((x+pnl(P,Q))[S0:])))
        if i in (4,49): print(i,np.round(np.mean(sr,0),3),flush=True)
    sr=np.array(sr); print('real v2 net',round(real,2),'turnover',round(tr,3),'random net mean',sr[:,0].mean().round(2),'95th',np.percentile(sr[:,0],95).round(2),'max',sr[:,0].max().round(2),'| random gross 95th',np.percentile(sr[:,1],95).round(2),'max',sr[:,1].max().round(2),'turnover',sr[:,2].mean().round(3),'| random + trend: mean',sr[:,3].mean().round(2),'95th',np.percentile(sr[:,3],95).round(2),'max',sr[:,3].max().round(2))
