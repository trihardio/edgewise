"""Second engine: what can time the whole market, long, flat or short? Judged on BTC+ETH and on the top-30 basket."""
from core import *
P=Panel(); G=Sig(P)
E=['flowM','carryM','flowOI']; T=sum(hold(fifths(P,G(E,t)),10) for t in (40,80))/2; T.astype(np.float32).to_parquet(HERE/'data/T_E3.parquet')
x=pnl(P,T)
c=P.c; v=(c.pct_change(fill_method=None).rolling(30,min_periods=20).std()*365**.5)
def ts(sgn,coins=None,top=None,volt=.2,cap=1):
    """sgn: day x coin position sign in [-1,1]; risk volt a coin, equal split"""
    u=(P.rank<=top)&(P.age>=60) if top else pd.DataFrame(np.isin(P.cols,coins)[None].repeat(len(P.idx),0),P.idx,P.cols)
    w=(sgn*(volt/v)).clip(-cap,cap).where(u); return w.div(u.sum(axis=1),axis=0).fillna(0)
BE=['binance:BTCUSDT','binance:ETHUSDT']
S0="2021-01-01"
def rp(n,T_):
    y=pnl(P,T_); s=line(f'{n} c{y[S0:].corr(x[S0:]):.2f}',y,'a7',S0); z=(x/x[S0:].std()+.6*y/y[S0:].std()); print(f"      with book (0.6 risk): {g(z['2021':]):.2f} | 22-26 {g(z['2022':]):.2f} book alone {g(x['2021':]):.2f} {g(x['2022':]):.2f}"); return y
def tr(lbs): return sum(np.sign(c/c.shift(n)-1) for n in lbs)/len(lbs)
A=(7,14,28,60,120)
# market-wide facts: z against own past year
u=P.uni(80); W=P.med.where(u)
mk=lambda F:(pd.DataFrame(F,P.idx,P.cols).where(u)*W).sum(axis=1)/(W.where(pd.DataFrame(F,P.idx,P.cols).notna())).sum(axis=1)
zz=lambda s:((s-s.rolling(365,min_periods=120).mean())/s.rolling(365,min_periods=120).std())
R=G.R
M={'flow7':zz(mk(R['tk7'])),'flow28':zz(mk(R['tk28'])),'fund7':zz(mk(R['fu7'])),'ls7':zz(mk(R['ls7'])),'oi30':zz(mk(R['oi30']))}
one=pd.DataFrame(1.,P.idx,P.cols)
p=-np.tanh(M['ls7']).fillna(0); rp('mkt against the crowd',ts(one.mul(p,axis=0),BE)); rp('mkt flow28-ls7',ts(one.mul(np.tanh(M['flow28'].fillna(0)-M['ls7'].fillna(0)),axis=0),BE)); rp('trend BE sh1 + flow28 - ls7',ts(((tr(A)).add(np.tanh(M['flow28'].fillna(0)-M['ls7'].fillna(0)),axis=0)/2),BE))
br=((c>c.rolling(30).mean())&u).sum(axis=1)/u.sum(axis=1); rp('breadth>.5 long BE',ts(one.mul((br>.5).astype(float),axis=0),BE))
fm=np.tanh(M['flow28']).fillna(0); rp('trend BE x flow',ts(tr(A).clip(lower=0).mul((fm>0)*1.,axis=0),BE))
# each coin's own flow through time
o=pd.DataFrame(R['tk7']-pd.DataFrame(R['tk7']).rolling(180,min_periods=60).mean().to_numpy(),P.idx,P.cols); rp('own flow top30 sign',ts(np.sign(o),top=30))
rp('trend+own flow agree top30',ts(((np.sign(o)+tr(A))/2),top=30))
