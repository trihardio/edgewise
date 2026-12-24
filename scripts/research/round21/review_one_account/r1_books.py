"""Do the lab's trade lists, on MY prices, give the returns that earlier reviewers got for each book?"""
import numpy as np, pandas as pd, glob, os, warnings; warnings.filterwarnings('ignore')
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.abspath(H+'/../..')+'/'; L=H+'/../one_account/data/'
S=pd.date_range('2020-01-01','2026-12-01',freq='4h')[:-1]
z=np.load(H+'/data/px_binance.npz'); y=np.load(H+'/data/px_bybit.npz')
syms=list(z['syms'])+['bybit:'+s for s in y['syms']]; ix={s:i for i,s in enumerate(syms)}
ret=np.concatenate([z['ret'],y['ret']],1); fund=np.concatenate([z['fund'],y['fund']],1)
r0=np.nan_to_num(ret); MAJ={'BTCUSDT','ETHUSDT','BNBUSDT','SOLUSDT','XRPUSDT'}
rate=np.array([0.0007 if s.split(':')[-1] in MAJ else 0.0015 for s in syms])
def load(p):
    d=pd.read_csv(p); s=pd.Series(d.iloc[:,1].values,pd.to_datetime(d.iloc[:,0],utc=True).dt.tz_localize(None).dt.normalize()); return s
def simT(T,drift=True):
    """row d is reached at 00:00 of d+1. Returns daily returns, gross of cost, cost, and trades [step,sym]."""
    miss=[c for c in T.columns if c not in ix]; cols=[c for c in T.columns if c in ix]; j=[ix[c] for c in cols]
    T.index=pd.DatetimeIndex(T.index).tz_localize(None) if T.index.tz else pd.DatetimeIndex(T.index)
    t=T[cols].fillna(0).values.astype('f8'); n=len(S); w=np.zeros(len(cols)); dW=np.zeros((n,len(cols)),'f4'); g=np.zeros(n); c=np.zeros(n)
    at=S.searchsorted(T.index+pd.Timedelta(days=1)); m={a:k for k,a in enumerate(at) if a<n}; rr=r0[:,j]; ff=fund[:,j]; q=rate[j]
    for i in range(n):
        if i in m: d=t[m[i]]-w; dW[i]=d; c[i]=np.abs(d)@q; w=t[m[i]].copy()
        x=w@rr[i]-w@ff[i]; g[i]=x
        w=w*(1+rr[i])/(1+x) if drift else w
    return g,c,dW,j,miss
def daily(g): return pd.Series(g,S).groupby(S.normalize()).apply(lambda v:(1+v).prod()-1)
def simE(E):
    n=len(S); k=S.searchsorted(pd.DatetimeIndex(E.ts).tz_localize(None),side='right')-1; miss=sorted(set(E.sym)-set(ix)); ok=E.sym.isin(ix).values
    cols=sorted(set(E.sym[ok])); jj={s:i for i,s in enumerate(cols)}; j=[ix[s] for s in cols]; dW=np.zeros((n,len(cols)),'f4')
    np.add.at(dW,(k[ok],E.sym[ok].map(jj).values),E.dw.values[ok]); w=np.zeros(len(cols)); g=np.zeros(n); c=np.bincount(k,np.abs(E.dw.values)*E.rate.values,n)
    for i in range(n):
        w=w+dW[i]; x=w@r0[i,j]-w@fund[i,j]; g[i]=x; w=w*(1+r0[i,j])/(1+x)
    return g,c,dW,j,miss,w
REF={'flow_v2':'round19/review_flowbook/rebuilt_flow_v2_fixed.csv','flow_machine':'round19/review_flowbook/rebuilt_flow_machine.csv','ml_book':'round19/review_ml_crypto/rebuilt_book_average.csv','picker':'round19/review_ml_crypto/rebuilt_picker_average_with_december.csv','miner':'round20/review_alpha_miner/returns_miner_all_corrected.csv','bounce':'round19/review_rescue_crypto/returns_failed_bounce_corrected.csv','listing':'round19/review_shorts/returns_listing_short_review.csv','unlock':'round19/review_shorts/returns_unlock_short_review.csv','venue':'round19/review_events/returns_venue_fade_corrected.csv','lean':'round20/review_insider_crypto/returns_big_money_lean_rebuilt.csv','team':'round20/review_insider_crypto/returns_team_fund_exit_corrected.csv'}
def st(s): s=s['2022':'2026-11-30']; return '%6.1f%% S%5.2f'%(100*((1+s).prod()**(365/len(s))-1),s.mean()/s.std()*365**.5)
if __name__=='__main__':
    for b in REF:
        p=L+f'T_{b}.parquet'
        if os.path.exists(p):
            T=pd.read_parquet(p); o=[]
            for dr in (True,False):
                g,c,dW,j,miss=simT(T,dr); o.append(daily(g-c)); 
            a,a2=o; extra='nodrift '+st(a2); hrs=''
        else:
            E=pd.read_parquet(L+f'E_{b}.parquet'); g,c,dW,j,miss,w=simE(E); a=daily(g-c); extra='endpos %.3f'%np.abs(w).sum(); hrs=''
        s0=np.flatnonzero(np.abs(dW).sum(1)); a=a[S[s0[0]]:]
        line=f"{b:13s} own {st(a)} {extra} cost/yr {100*c[S>='2022'].sum()/4.92:.1f} missing {len(miss)} {miss[:3]} {hrs}"
        if REF[b]:
            f=load(R+REF[b]); f=f[~f.index.duplicated()]; q=pd.concat([a,f],axis=1).dropna()['2022':]; line+=f" | reviewer {st(f[a.index[0]:])} corr {q.corr().iloc[0,1]:.3f} n{len(q)}"
        lr=L+f'R_{b}.csv'
        if os.path.exists(lr): f=load(lr); q=pd.concat([a,f],axis=1).dropna()['2022':]; line+=f" | labR {st(f[a.index[0]:])} corr {q.corr().iloc[0,1]:.3f}"
        print(line,flush=True)
