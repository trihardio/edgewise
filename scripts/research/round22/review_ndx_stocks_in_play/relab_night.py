"""The lab's own night model (its code imported), trained as the lab trains, scoring every row, also nights that later moved over 60%. gn = facts at the exact close, gn2 = facts at a 15:49 price (close off by the measured 0.091 ATR, volume off by 10%). -> data/labn_{year}.parquet"""
import sys,numpy as np,pandas as pd
from pathlib import Path
H=Path(__file__).resolve().parent; D=H/'data'; sys.path.insert(0,str(H.parent/'ndx_stocks_in_play'))
import model2 as M, model4 as G
from relab_load import every
F=[f for f in M.F if f not in ('xg','ga','sgap','mg','hg')]; G.F=F+['news','erl','dow','dom']
def load(y): x=M.load(y); return x[x.xg.abs()<.6].assign(k8=0,er=False).reset_index(drop=True)
def early(x,rng):
    z=rng.normal(size=len(x))*.091*x.atr; lo=(1+x.plow)/(1+x.pret); r=((1-lo)/x.clv.where(x.clv>.02)).fillna(x.atr).clip(lower=1e-4); t=x.copy()
    for a in ('pday','pret','r5','r20','hh'): t[a]=(1+x[a])*(1+z)-1
    t['raw']=x.raw*(1+z); t['clv']=((1+z-lo)/r).clip(0,1)
    for a,n in (('io5',5),('io20',20),('io60',60),('io250',250)): t[a]=x[a]+z/n
    t['prv']=x.prv*np.exp(rng.normal(size=len(x))*.1); return t
e=pd.concat([load(y)[F] for y in (2010,2011,2012)]); E={f:np.unique(np.nanquantile(e[f],np.linspace(.005,.995,G.B-3))) for f in F}|{'news':[.5,1.5],'erl':[.5,1.5,2.5],'dow':[.5,1.5,2.5,3.5],'dom':list(np.arange(1.5,31))}; XX,YY=[],[]; Y0,Y1=int(sys.argv[1]),int(sys.argv[2])
for y in range(2010,Y1+1):
    if y>=Y0:
        x=every(y); o=x[['sym','d','xg']].copy(); x=x.assign(k8=0,er=False); g=G.fit(np.concatenate(XX),np.concatenate(YY),np.concatenate([G.bins(x,E),G.bins(early(x,np.random.default_rng(y)),E)])); o['gn'],o['gn2']=g[:len(x)],g[len(x):]; o.to_parquet(D/f'labn_{y}.parquet',index=False); print(y,len(x),flush=True)
    x=load(y); u=np.clip(x.ga.values,-2,2); u=(u-pd.Series(u).groupby(x.d.values).transform('mean').values).astype('float32'); XX.append(G.bins(x,E)); YY.append(u)
