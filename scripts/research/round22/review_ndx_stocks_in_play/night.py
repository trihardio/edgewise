"""Night book: own trees, or the lab's trees scored on every row. k best long, k worst short, close to next bar's open minus the measured loss; yearly choice over k and volume floor."""
import sys,numpy as np,pandas as pd,pyarrow.parquet as pq
from pathlib import Path
from day import sr,stat
H=Path(__file__).resolve().parent; D=H/'data'; L=H.parent/'ndx_stocks_in_play/data'
def mine():
    A=[]
    for y in range(2013,2027):
        p=pd.read_parquet(D/f'pr_night_{y}.parquet'); x=pq.read_table(D/'p.parquet',columns=['sym','d','l','c','pc','no','sc','sno','adv','atr','raw','nq'],filters=[('d','>=',pd.Timestamp(f'{y}-01-01')),('d','<',pd.Timestamp(f'{y+1}-01-01'))]).to_pandas()
        x=x.merge(p,on=['sym','d']); A.append(x[(x.adv>=5e7)&(x.raw*x.c/x.pc>=5)])
    x=pd.concat(A,ignore_index=True); x['e']=(x.no/x.c-1)-(x.sno/x.sc-1); x['ns']=x.l/x.pc-1<=-.10; x['s']=x.t0; cal=np.sort(x.d.unique()); x['d']=x.d.map(dict(zip(cal[:-1],cal[1:]))); return x.dropna(subset=['e','d'])  # dated by the exit, as the lab does
def lab():
    x=pd.concat([pd.read_parquet(f) for f in sorted(D.glob('labn_*.parquet'))]).rename(columns={'xg':'e','gn':'s'}); q=pq.read_table(L/'panel.parquet',columns=['sym','d','adv','atr','raw','plow'],filters=[('adv','>=',5e7),('d','>=',pd.Timestamp('2013-01-01'))]).to_pandas()
    x=x.merge(q,on=['sym','d']); x['ns']=x.plow<=-.10; x['nq']=x.sym.isin(set(pd.read_csv(L/'nasdaqlisted.txt',sep='|').Symbol.dropna())); return x
def true_price(x):
    m=pd.read_parquet(D/'miss.parquet'); m['m']=m.m.astype('datetime64[us]'); m=m.drop_duplicates(['sym','m']); f=x[['sym','d']].assign(m=x.d.dt.to_period('M').dt.to_timestamp().astype('datetime64[us]')).merge(m,on=['sym','m'],how='left').f.fillna(1).values; return x.raw.values/f
def book(x,k,side=.0005,bor=.0001,parts=False):
    s=x[~x.ns]; s=s[s.groupby('d').s.rank(method='first')<=k]; l=x[x.groupby('d').s.rank(method='first',ascending=False)<=k]
    a=(-s.e-bor-.0009*s.atr).groupby(s.d).mean(); b=(l.e-.0086*l.atr).groupby(l.d).mean(); return (a,b,s,l) if parts else ((a+b)/2-2*side).dropna()
def run(x,nm,save=None):
    V=[(k,m) for k in (3,5,10,15) for m in (5e7,1e8,3e8)]; T=pd.DataFrame({f'{k}|{m/1e6:.0f}':book(x[x.adv>=m],k) for k,m in V}).fillna(0); pk={y:T[T.index.year<y].apply(sr).idxmax() for y in range(2015,2027)}; g=lambda t:pd.concat([t.loc[t.index.year==y,b] for y,b in pk.items()]); z=g(T)
    print('\n==',nm,'picks',' '.join(pk.values())); print(stat(z,'chain')); print(stat(z[z.index.year!=2020],'  without 2020')); U=pd.DataFrame({f'{k}|{m/1e6:.0f}':book(x[x.adv>=m],k,.001) for k,m in V}).fillna(0); print(stat(g(U),'  2x costs')); print(stat(T[T.index.year>=2015].mean(axis=1),'  mean of versions'))
    a,b,s,l=book(x,3,parts=True); print('  3|50 gross-of-cost bps a name after auction loss: short',round(a.mean()*1e4,1),'long',round(b.mean()*1e4,1),'worst nights',[(str(d)[:10],round(v*100,1)) for d,v in z.nsmallest(4).items()])
    if save: z.rename_axis('date').rename('ret').to_csv(D/save)
    return z
if __name__=='__main__':
    for nm,f in (('own trees',mine),('lab trees',lab)):
        x=f(); print(nm,'rows',len(x)); run(x,nm+', every row',f'night_{nm[:3]}_all.csv')
        if nm=='lab trees': run(x[x.e.abs()<.6],nm+", lab's filter on the traded move")
        x=x[true_price(x)>=5]; run(x,nm+', every row, true price $5+',f'night_{nm[:3]}_true.csv')
