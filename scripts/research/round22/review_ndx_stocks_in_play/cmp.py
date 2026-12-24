"""Day book on the lab's own scores (relab.py), step by step without its faults, and own models beside it."""
import sys,numpy as np,pandas as pd,pyarrow.parquet as pq
from pathlib import Path
import day as Y
from day import sr,stat,book,chain,legs
from night import true_price
H=Path(__file__).resolve().parent; D=H/'data'; L=H.parent/'ndx_stocks_in_play/data'
def lab():
    p=pd.concat([pd.read_parquet(f) for f in sorted(D.glob('lab_*.parquet'))]); q=pq.read_table(L/'panel.parquet',columns=['sym','d','o','c','adv','atr','raw','plow','gap','sday'],filters=[('adv','>=',5e7),('d','>=',pd.Timestamp('2013-01-01'))]).to_pandas()
    x=p.merge(q,on=['sym','d']); x['e']=x.c/x.o-1-x.sday; x['nq']=x.sym.isin(set(pd.read_csv(L/'nasdaqlisted.txt',sep='|').Symbol.dropna())); x['noshort']=(x.plow<=-.10)|(x.gap<=-.08); return x
def score(x):
    r=lambda a:x.groupby('d')[a].rank(pct=True); x=x.assign(x0=(x.gu+x.pu-x.groupby('d').pu.transform('mean'))/2*x.atr*1e4)
    for k in '1b2': x['m'+k]=r('pu'+k)+r('gu'+k)
    return x
def run(x,nm,rk,loss=.0084,save=None,quiet=False):
    days=pd.Index(np.sort(x.d.unique())); T,T2={}, {}
    for M in (5,7,10):
        s,l=legs(x,M,rk)
        for g in (-1e9,0,10,20,30,40): k=f'M{M}g{max(g,-1):.0f}'; T[k]=book(s,l,M,g,days,.0005,loss); T2[k]=book(s,l,M,g,days,.001,loss)
    T,T2=pd.DataFrame(T),pd.DataFrame(T2); f,pk=chain(T); z=f(T); print(stat(z,nm))
    if not quiet: print(stat(f(T2),'   2x costs')); print(stat(T[T.index.year>=2015].mean(axis=1),'   mean of 18')); print('   picks',' '.join(pk.values()),'worst',[(str(d)[:10],round(v*100,1)) for d,v in z.nsmallest(3).items()])
    if save: z.rename_axis('date').rename('ret').to_csv(D/save)
    return z
if __name__=='__main__':
    x=lab(); n=x[x.nq]; print('rows',len(x),'Nasdaq',len(n))
    a=score(x[x.e.abs()<.8]); run(a[a.nq],"A lab as claimed",'m1'); run(a[a.nq],"A second noise draw",'mb',quiet=True); del a
    b=score(x); run(b[b.nq],'B no filter on the move','m1'); run(b[b.nq],'B second draw','mb',quiet=True); del b
    t=x[true_price(x)>=5]; c=score(t); run(c[c.nq],'C and true price $5+','m1',save='day_lab_C.csv'); run(c[c.nq],'C second draw','mb',quiet=True); run(c[c.nq],'D noise 0.19 ATR as measured','m2',save='day_lab_D.csv'); run(c,'D all US','m2',quiet=True)
    s,l=legs(c[c.nq],5,'m2'); s=s[s.x0<-10]; l=l[l.x0>10]; print('M5 g10 bps a name before costs: short',round(-s.e.mean()*1e4,1),'t',round(-s.groupby('d').e.mean().mean()/s.groupby('d').e.mean().std()*s.d.nunique()**.5,1),'long',round(l.e.mean()*1e4,1),'t',round(l.groupby('d').e.mean().mean()/l.groupby('d').e.mean().std()*l.d.nunique()**.5,1))
    del x,t,c; y=Y.data(); y=y[true_price(y)>=5]
    for k in '012':
        m=lambda q:y[q+k]-y.groupby('d')[q+k].transform('mean'); y['x'+k]=(m('t')+m('r'))/2*y.atr*1e4; y['m'+k]=y.groupby('d')['t'+k].rank(pct=True)+y.groupby('d')['r'+k].rank(pct=True)
    run(y[y.nq],'own models, C','m1',save='day_own_C.csv'); run(y[y.nq],'own models, D','m2',save='day_own_D.csv')
