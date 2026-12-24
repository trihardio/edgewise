"""The lab's own two day models (its code imported, nothing written there), trained as the lab trains, but scoring every row, also those its filter on the traded move removes. Two noise sizes and a second draw. usage: relab.py Y0 Y1 -> data/lab_{year}.parquet"""
import sys,numpy as np,pandas as pd
from pathlib import Path
H=Path(__file__).resolve().parent; D=H/'data'; sys.path.insert(0,str(H.parent/'ndx_stocks_in_play'))
import model2 as M, model4 as G
from model import gram
def every(y):
    x=pd.read_parquet(M.D/'panel.parquet',filters=[('d','>=',pd.Timestamp(y,1,1)),('d','<=',pd.Timestamp(y,12,31))]); x['xg']=x.gap-x.sgap; x['ga']=x.xg/x.atr; x['oc']=x.c/x.o-1-x.sday
    return x[(x.raw>=5)&(x.gap.abs()<3)&(x.n>60)&(x.adv>=5e7)&(x.atr>0)].reset_index(drop=True)
Y0,Y1=int(sys.argv[1]),int(sys.argv[2]); e=pd.concat([M.load(y)[M.F] for y in (2010,2011,2012)]); E1={f:np.unique(np.nanquantile(e[f],M.Q)) for f in M.F}
E2={f:np.unique(np.nanquantile(e[f],np.linspace(.005,.995,G.B-3))) for f in M.F}; del e; E2|={'news':[.5,1.5],'erl':[.5,1.5,2.5],'dow':[.5,1.5,2.5,3.5],'dom':list(np.arange(1.5,31))}; XX,YY,S=[],[],None
for y in range(2010,Y1+1):
    if y>=Y0:
        x=every(y); b=np.linalg.solve(S[0]+np.eye(len(S[1]))*300,S[1]); o=x[['sym','d']].copy(); Z=[G.bins(x,E2)]; o['pu']=b[M.design(x,E1)[0]].sum(1); names=['gu']
        for tag,sd,seed in (('1',.11,1),('b',.11,2),('2',.19,3)):
            n=x.copy(); n['xg']=x.xg-np.random.default_rng(1000*seed+y).normal(0,1,len(x))*sd*x.atr; n['ga']=n.xg/n.atr; o['pu'+tag]=b[M.design(n,E1)[0]].sum(1); Z.append(G.bins(n,E2)); names.append('gu'+tag)
        p=G.fit(np.concatenate(XX),np.concatenate(YY),np.concatenate(Z)).reshape(len(names),-1)
        for a,v in zip(names,p): o[a]=v
        o.to_parquet(D/f'lab_{y}.parquet',index=False); print(y,len(x),flush=True)
    x=M.load(y); u=np.clip(x.oc.values/np.clip(x.atr.values,.005,.5),-3,3); i,p=M.design(x,E1); A,B=gram(i,p,u,np.ones(len(x))); S=[A,B] if S is None else [S[0]+A,S[1]+B]; XX.append(G.bins(x,E2)); YY.append((u-pd.Series(u).groupby(x.d.values).transform('mean').values).astype('float32'))
