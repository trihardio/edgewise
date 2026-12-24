"""Own limit-on-open day book. Rank on a 09:27 gap (open + 0.11 or 0.19 ATR of noise), fill only when the model still expects g bps at the open. Returns against SPY."""
import sys,numpy as np,pandas as pd,pyarrow.parquet as pq
from pathlib import Path
H=Path(__file__).resolve().parent; D=H/'data'
def sr(z): return z.mean()/z.std()*252**.5
def stat(z,n=''):
    q=(1+z).cumprod(); y=z.groupby(z.index.year).apply(lambda v:(1+v).prod()-1)
    return f"{n:34s} cagr {100*(q.iloc[-1]**(252/len(z))-1):6.1f} SR {sr(z):5.2f} dd {100*(q/q.cummax()-1).min():5.0f} bps {z.mean()*1e4:5.1f} | "+' '.join(f'{100*v:.0f}' for v in y)
def data(cols=()):
    A=[]
    for y in range(2013,2027):
        p=pd.read_parquet(D/f'pr_day_{y}.parquet'); x=pq.read_table(D/'p.parquet',columns=['sym','d','o','c','adv','atr','raw','oc','sday','sg','gap','plow','nq',*cols],filters=[('d','>=',pd.Timestamp(f'{y}-01-01')),('d','<',pd.Timestamp(f'{y+1}-01-01'))]).to_pandas()
        x=x.merge(p,on=['sym','d']); A.append(x[(x.adv>=5e7)&(x.raw>=5)])
    x=pd.concat(A,ignore_index=True); x['e']=x.oc-x.sday
    for k in '012':
        m=lambda a:x[a+k]-x.groupby('d')[a+k].transform('mean'); x['x'+k]=(m('t')+m('r'))/2*x.atr*1e4; x['m'+k]=x.groupby('d')['t'+k].rank(pct=True)+x.groupby('d')['r'+k].rank(pct=True)
    x['noshort']=(x.plow<=-.10)|(x.gap<=-.08); return x
def legs(x,M,rk='m1'):
    s=x[~x.noshort]; s=s[s.groupby('d')[rk].rank(method='first')<=M]; l=x[x.groupby('d')[rk].rank(method='first',ascending=False)<=M]; return s,l
def book(s,l,M,g,days,side=.0005,loss=0.,ex='x0'):
    s=s[s[ex]<-g]; l=l[l[ex]>g]; S=lambda v,e:e.groupby(v.d).sum().reindex(days).fillna(0); n=lambda v:v.groupby('d').size().reindex(days).fillna(0)
    return (S(l,l.e-loss*l.atr)-S(s,s.e+loss*s.atr)-2*side*(n(s)+n(l))-.0002*(n(l)-n(s)).abs())/(2*M)
def chain(T,y0=2015):
    pk={y:T[T.index.year<y].apply(sr).idxmax() for y in range(y0,2027)}; return lambda t:pd.concat([t.loc[t.index.year==y,b] for y,b in pk.items()]),pk
if __name__=='__main__':
    x=data(); days=pd.Index(np.sort(x.d.unique())); print('rows',len(x),'days',len(days))
    G=(-1e9,0,10,20,30,40); LOSS=.0085
    for nm,u in (('Nasdaq',x[x.nq]),('all US',x)):
        for rk in ('m0','m1','m2'):
            T,T2,T0={}, {}, {}
            for M in (5,7,10):
                s,l=legs(u,M,rk)
                for g in G: k=f'M{M}g{max(g,-1):.0f}'; T[k]=book(s,l,M,g,days,.0005,LOSS); T2[k]=book(s,l,M,g,days,.001,LOSS); T0[k]=book(s,l,M,g,days)
            T,T2,T0=map(pd.DataFrame,(T,T2,T0)); f,pk=chain(T); print(nm,rk,'picks',' '.join(pk.values())); print(stat(f(T),'chain after auction loss')); print(stat(f(T2),'  2x costs')); print(stat(f(T0),"  bar's open, no loss"))
            if rk=='m1': f(T).rename_axis('date').rename('ret').to_csv(D/f"mine_{nm.replace(' ','_')}.csv")
        s,l=legs(u,5); s=s[s.x0<-10]; l=l[l.x0>10]; print(nm,'M5 g10 gross bps: short',round(-s.e.mean()*1e4,1),'long',round(l.e.mean()*1e4,1),'n',len(s),len(l))
