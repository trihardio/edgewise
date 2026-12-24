"""Can a limit order do what the lab's book does? The lab's models score each of the 10 + 10 candidates on a ladder of opening prices; the order fills only on the right side of ONE limit price. usage: limit.py Y0 Y1 -> data/lim_{year}.parquet"""
import sys,numpy as np,pandas as pd
from pathlib import Path
H=Path(__file__).resolve().parent; D=H/'data'; sys.path.insert(0,str(H.parent/'ndx_stocks_in_play'))
import model2 as M, model4 as G
from model import gram
from relab_load import every
Y0,Y1=int(sys.argv[1]),int(sys.argv[2]); e=pd.concat([M.load(y)[M.F] for y in (2010,2011,2012)]); E1={f:np.unique(np.nanquantile(e[f],M.Q)) for f in M.F}; NQ=set(pd.read_csv(M.D/'nasdaqlisted.txt',sep='|').Symbol.dropna())
E2={f:np.unique(np.nanquantile(e[f],np.linspace(.005,.995,G.B-3))) for f in M.F}; del e; E2|={'news':[.5,1.5],'erl':[.5,1.5,2.5],'dow':[.5,1.5,2.5,3.5],'dom':list(np.arange(1.5,31))}; XX,YY,S=[],[],None
LAD=np.arange(-15,16)*.1  # opening price around the 09:27 price, in ATR
for y in range(2010,Y1+1):
    if y>=Y0:
        x=every(y); p=pd.read_parquet(D/f'lab_{y}.parquet'); x=x.merge(p,on=['sym','d']); mp=x.groupby('d').pu.transform('mean')
        x['m2']=x.groupby('d').pu2.rank(pct=True)+x.groupby('d').gu2.rank(pct=True); x['mp']=mp; n=x[x.sym.isin(NQ)].copy(); s=n[~((n.plow<=-.10)|(n.gap<=-.08))]; s=s[s.groupby('d').m2.rank(method='first')<=10].assign(side=-1); l=n[n.groupby('d').m2.rank(method='first',ascending=False)<=10].assign(side=1)
        c=pd.concat([s,l]).reset_index(drop=True); e2=np.random.default_rng(3000+y).normal(0,1,len(x)); k=pd.Series(-e2*.19*x.atr.values,index=pd.MultiIndex.from_arrays([x.sym,x.d])); g0=c.xg.values+k.reindex(pd.MultiIndex.from_arrays([c.sym,c.d])).values  # the same 09:27 gap relab.py used
        b=np.linalg.solve(S[0]+np.eye(len(S[1]))*300,S[1]); q=c.loc[c.index.repeat(len(LAD))].copy(); q['xg']=np.repeat(g0,len(LAD))+np.tile(LAD,len(c))*q.atr.values; q['ga']=q.xg/q.atr; pu=b[M.design(q,E1)[0]].sum(1); gu=G.fit(np.concatenate(XX),np.concatenate(YY),G.bins(q,E2))
        ex=((gu+pu-q.mp.values)/2*q.atr.values*1e4).reshape(len(c),-1); o=c[['sym','d','side','atr','xg','m2','oc','gu','pu','mp']].copy(); o['g0']=g0
        for g in (0,10,20):  # limit: walk from the good end of the ladder, stop at the first price that no longer pays g
            z=(ex<-g) if g else (ex<0); z=np.where(c.side.values[:,None]<0,z,ex>g); w=np.where(c.side.values[:,None]<0,z[:,::-1],z); good=np.cumprod(w,1).sum(1); lad=np.where(c.side<0,LAD[::-1][np.clip(good-1,0,30)],LAD[np.clip(good-1,0,30)]); o[f'L{g}']=np.where(good>0,g0+lad*c.atr.values,np.where(c.side<0,9.,-9.))
        o.to_parquet(D/f'lim_{y}.parquet',index=False); print(y,len(o),flush=True)
    x=M.load(y); u=np.clip(x.oc.values/np.clip(x.atr.values,.005,.5),-3,3); i,p=M.design(x,E1); A,B=gram(i,p,u,np.ones(len(x))); S=[A,B] if S is None else [S[0]+A,S[1]+B]; XX.append(G.bins(x,E2)); YY.append((u-pd.Series(u).groupby(x.d.values).transform('mean').values).astype('float32'))
