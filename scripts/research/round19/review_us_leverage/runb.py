"""Engine B: my rotation + dips parts plus bitcoin sleeve; signal on UTC bar of day t, filled at the close of t+1, earns from t+2."""
from checks import *
R,D=parts(); T=(R+D)/2; raw=pd.read_parquet('data/raw.parquet')
def sleeve(tick='BTC-USD',fee=.0025,trend=True):
    p=raw['Adj Close'][tick].dropna().reindex(idx); r=p.pct_change(fill_method=None); px=p
    s=sum((px>px.rolling(n).mean())*1. for n in(20,50,100,200))/4 if trend else (px.notna())*1.
    e=(s*(.2/(r.ewm(span=32,min_periods=20).std()*252**.5))).fillna(0); return e.where(e.index>='2015-07-01',0),(r.fillna(0)-fee/252)
def bookB(E,cap,step=.2):
    rr=CC.fillna(0).assign(BTC=BR); lev=pd.Series({**LEV,'BTC':1.}); x,e=rr.values,E.values; C=np.zeros((6,6)); a=2/33; v=np.zeros(len(e))
    for i in range(len(e)): C=(1-a)*C+a*np.outer(x[i],x[i]); v[i]=(e[i]@C@e[i]*252)**.5
    t=E.mul((cap/pd.Series(v,E.index).replace(0,np.nan)).clip(upper=1).fillna(1),axis=0); t=t.div((t/lev).sum(axis=1).clip(lower=1),axis=0)
    o=t.values.copy(); h=np.zeros(6)
    for i in range(len(o)):
        for j in range(6):
            if abs(o[i,j]-h[j])>=step or (o[i,j]==0 and h[j]): h[j]=o[i,j]
        o[i]=h
    w=o/lev.values; return pd.DataFrame(w/np.maximum(w.sum(1),1)[:,None],E.index,E.columns)
def runB(W,cost=.0005,bcost=None):
    n,o=W.shift(1).fillna(0),W.shift(2).fillna(0); fo=FO.assign(BTC=BR); fi=FI.assign(BTC=0.); k=pd.Series({**{a:cost for a in A},'BTC':cost if bcost is None else bcost})
    g1=(o*fo).sum(axis=1)+(1-o.sum(axis=1))*cash; d=(o*(1+fo)).div(1+g1,axis=0); return (1+g1)*(1-((n-d).abs()*k).sum(axis=1))*(1+(n*fi).sum(axis=1))-1
def chain(e,shares=(0,.2,.35),cost=.0005,first=2018,lim=.5):
    W={(s,k,c):bookB((T*(1-s)).assign(BTC=e*s).loc['2012':].reindex(idx).fillna(0)*k,c) for s in shares for k,c in((1,.4),(1.5,.4),(2,.5),(3,.6),(4,.8))}
    RR={q:runB(w,cost)['2015-07':] for q,w in W.items()}; pk={}
    for y in range(first,2027):
        def sc(q): 
            p=RR[q][:str(y-1)]; c=(1+p).cumprod(); d=(1-c/c.cummax()).max(); return np.log1p(p).mean() if d<=lim else -d
        pk[y]=max(RR,key=sc)
    w=pd.concat([W[pk[first]][:str(first-1)]]+[W[q].loc[str(y)] for y,q in pk.items()]); return runB(w,cost)[str(first):],pk,W
if __name__=='__main__':
    e,BR=sleeve(); globals()['BR']=BR
    lab=pd.read_csv('../us_leverage/returns_leveraged_engine_B.csv',index_col=0,parse_dates=True).ret; show('lab B',lab)
    r,p,W=chain(e); show('mine B rolling',r); print(yearly(r)); print({y:q for y,q in p.items()}); print('corr',round(pd.concat([r,lab],axis=1).corr().iloc[0,1],4)); r.rename('ret').rename_axis('date').to_csv('data/B_rolling.csv')
    show('B 2x cost',chain(e,cost=.001)[0]); show('B share 0 (engine A picks)',chain(e,shares=(0,))[0])
    for s in(0,.2,.35): show(f'fixed share {s} size3 cap60',runB(W[s,3,.6])['2018':])
    show('fixed .35 from 2024 (real fund era)',runB(W[.35,3,.6])['2024':]); show('fixed 0 from 2024',runB(W[0,3,.6])['2024':])
    h,_=sleeve(trend=False); show('BTC held (no trend), rolling',chain(h)[0])
    b=raw['Adj Close']['IBIT'].pct_change(fill_method=None).reindex(idx); BR2=BR.copy(); BR=BR.where(b.isna(),b); show('B rolling, real IBIT closes 2024+',chain(e)[0])
