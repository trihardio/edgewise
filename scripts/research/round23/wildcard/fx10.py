"""Resting orders around the Tokyo fix. Sell limit k bp over the 09:50 price, live 09:50 to 09:57, must be passed by 0.3 bp to count as filled (bid bars); what is not filled is skipped or sold at 09:57.
Buy back: limit j bp under the fill, live to T, else at the market at T. Commission 0.2 bp a side; market orders also pay half the quoted spread + 0.1."""
from fxlib import *; from jpcal import *
from fx6 import K,stat,yearly
u=pd.read_parquet(H/'data/uj_hl.parquet'); J=bank_days('2001-01-04','2026-12-10'); go=gotobi(J); pay=go.values>0; yr=J.year.values
u['d']=u.index.normalize(); u['m']=u.index.hour*60+u.index.minute; u=u[u.d.isin(J)&(u.m>=590)&(u.m<=720)]
A={k:np.log(u.pivot(index='d',columns='m',values=k).reindex(index=J,columns=range(590,721)).astype('float64'))*1e4 for k in 'ohl'}
O=A['o'].bfill(axis=1,limit=5).values; Hi=A['h'].values; Lo=A['l'].values; w=lambda hh,mm:hh*60+mm-590
C=K.loc[yr,'09:55'].values; COM=.2
def trade(k,j,T,skip=True,mult=1.,thru=.3):
    p0=O[:,0]; lim=p0+k; win=Hi[:,1:7]; hit=(win>=lim[:,None]+thru); f=hit.any(1); e=np.where(f,1+hit.argmax(1),7); px=np.where(f,lim,O[:,7]); cost=np.where(f,COM*mult,C*mult)
    act=np.isfinite(p0)&np.isfinite(px)&(f|(not skip)); end=w(*T); out=O[:,end].copy(); oc=C*mult*1.
    if j is not None:
        t=np.arange(Lo.shape[1])[None,:]; ok=(t>e[:,None])&(t<end)&(Lo<=(px-j)[:,None]-thru); g=ok.any(1); out=np.where(g,px-j,out); oc=np.where(g,COM*mult,C*mult)
    r=px-out-cost-oc; r=np.where(act&np.isfinite(r)&(np.abs(r)<400),r,0.); return pd.Series(r/1e4,J),f
if __name__=='__main__':
    q=lambda y,m:'%+.2f/%+.1f(%d)'%((lambda v:(v.mean()*1e4,v.mean()/v.std()*len(v)**.5,len(v)))(y[m&(y.values!=0)]))
    print('bp a trade after cost / t (trades): pay 2001-16, pay 2017-26, pay 2017-26 at 2x, other days 2017-26')
    for k in (-1,0,2,4,6,10):
        for j in (None,3,6,10):
            for T in ((10,15),(10,45),(12,0)):
                if j is not None and T==(10,15): continue
                y,f=trade(k,j,T); y2,_=trade(k,j,T,mult=2); print('k',k,'j',j,T,'filled %.0f%%'%(100*f[pay].mean()),q(y,pay&(yr<2017)),q(y,pay&(yr>=2017)),q(y2,pay&(yr>=2017)),q(y,~pay&(yr>=2017)))
    for T in ((10,15),(10,45),(12,0)):
        y,f=trade(4,None,T,skip=False); print('unfilled sold at 09:57',T,q(y,pay&(yr<2017)),q(y,pay&(yr>=2017)))
