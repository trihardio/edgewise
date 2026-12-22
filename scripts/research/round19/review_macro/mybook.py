"""Reviewer's own trend-carry book, written from the claim text only."""
import pandas as pd, numpy as np, pathlib, sys
from scipy.optimize import nnls
H=pathlib.Path(__file__).parent; L=H.parent/'macro'/'data'; D=H/'data'
LAG=int(sys.argv[1]) if len(sys.argv)>1 else 2     # decide close t, fill close t+1, earn from t+1 -> t+2
VE=len(sys.argv)>2
import os
WIDE=os.environ.get('WIDE',''); ONLY=os.environ.get('ONLY',''); NOCLS=os.environ.get('NOCLS',''); TAG=os.environ.get('TAG','')
e={k:pd.read_parquet(L/f'e_{k}.parquet').astype('float64') for k in ['chg','carry','px']}
idx=e['chg'].index; names=list(pd.read_parquet(D/'my_chg_wide.parquet').columns) if WIDE else list(e['chg'].columns)
if WIDE: idx=idx[idx<='2024-03-28']
cut=pd.Timestamp('2024-03-28')
def join(mine,lab):
    m=pd.read_parquet(D/f"my_{mine}{'_wide' if WIDE else ''}.parquet")[names].reindex(idx)
    if not WIDE: m.loc[m.index>cut]=e[lab].loc[idx>cut]
    return m
chg=join('chg','chg'); carry=join('carry','carry')
roll=pd.read_parquet(D/f"my_roll{'_wide' if WIDE else ''}.parquet")[names].reindex(idx).fillna(0)
meta=pd.read_csv(L/'meta.csv',index_col=0); cfgA=pd.read_csv(L/'instrumentconfig.csv',index_col=0).AssetClass; cls=meta.cls.reindex(names).fillna(cfgA.reindex(names)).fillna('FX').replace({'Vol':'Equity'} if VE else {})
live=chg.notna().cumsum()>0; gone=chg[::-1].notna().cumsum()[::-1]>0     # after the last bar the market is out
c0=chg.fillna(0.)
sd=chg.ewm(span=35,min_periods=20).std().ffill(); sig=(.7*sd+.3*sd.rolling(2500,min_periods=60).mean()).where(live)
sig=sig.where(sig>0)
rn=(c0/sig.shift()).clip(-10,10); P=c0.cumsum().where(live); N=rn.fillna(0).cumsum().where(live)   # P price, N vol-normalised
ann=carry.ffill(limit=5)/(sig*16)
def clsmean(x): return x.T.groupby(cls).transform('mean').T
F={}
for f in [2,4,8,16,32,64]: F[f'ewmac{f}']=(P.ewm(span=f).mean()-P.ewm(span=4*f).mean())/sig
for n in [10,20,40,80,160,320]:
    hi,lo=P.rolling(n,min_periods=n//2).max(),P.rolling(n,min_periods=n//2).min(); F[f'brk{n}']=((P-(hi+lo)/2)/(hi-lo).where(hi>lo)).ewm(span=max(n//4,1)).mean()
for n in [21,63,126,252]: F[f'tsm{n}']=np.sign(P-P.shift(n))
for n in [5,20,60,125]: F[f'carry{n}']=ann.ewm(span=n).mean()
F['carryyr']=ann.rolling(250,min_periods=120).mean(); F['relcarry']=F['carry60']-clsmean(F['carry60'])
for n in [40,126,252]: x=(N-N.shift(n))/n**.5; F[f'xsmom{n}']=x-clsmean(x)
F['value5y']=-(N-N.shift(1250))/1250**.5
w=(N-N.shift(5)); m=(N-N.shift(21)); F['rev1w']=-w; F['xsrev1w']=-(w-clsmean(w)); F['xsrev1m']=-(m-clsmean(m))
for n in [125,250]: F[f'skew{n}']=-rn.rolling(n,min_periods=n//2).skew()
F['relskew']=F['skew250']-clsmean(F['skew250'])
for n in [16,32]: F[f'accel{n}']=F[f'ewmac{n}']-F[f'ewmac{n}'].shift(n)
for n in [8,32]: F[f'clstrend{n}']=clsmean(F[f'ewmac{n}'])
# same-month seasonality: mean normalised daily return in this calendar month over earlier years
mon=rn.groupby([idx.year,idx.month]).mean(); s={}
for k in range(1,13):
    q=mon.xs(k,level=1); s[k]=q.expanding(3).mean().shift().rolling(1).mean()
F['season']=pd.concat([s[k].assign(m=k).set_index('m',append=True) for k in s]).reindex(pd.MultiIndex.from_arrays([idx.year,idx.month])).set_axis(idx).where(live)
F['relseason']=F['season']-clsmean(F['season']); F['long']=live.astype(float).where(live)
ok=live&gone&sig.notna()&(live.cumsum()>260)
pool={}
for k in list(F):
    x=F.pop(k); a=x.abs().where(ok); size=(a.sum(axis=1).cumsum()/a.count(axis=1).cumsum()).shift().replace(0,np.nan)
    pool[k]=x.div(size,axis=0).clip(-2,2).where(ok).fillna(0).astype('float32')
F=pool; R=list(F)
if ONLY: R=[k for k in R if k.startswith(tuple(ONLY.split(',')))]; F={k:F[k] for k in R}
if NOCLS: ok=ok&~pd.Series(cls.isin(NOCLS.split(',')),names)
ncl=ok.T.groupby(cls).sum().T; nact=(ncl>0).sum(axis=1).clip(lower=1)
cw=pd.DataFrame({n:1/(nact*ncl[cls[n]].clip(lower=1)) for n in names}).where(ok,0.)
cost=meta.costvol.reindex(names)      # half spread + commission in daily vols, today
pre=np.where(idx.year<2000,3.,np.where(idx.year<2010,2.,1.))
csv=pd.read_csv(L/'spreadcosts.csv',index_col=0).SpreadCost; cfg=pd.read_csv(L/'instrumentconfig.csv',index_col=0)
unit=(pd.concat([csv,cfg.Slippage],axis=1).max(axis=1).reindex(names)+(cfg.PerBlock/cfg.Pointsize).reindex(names).fillna(0)+cfg.Percentage.reindex(names).fillna(0)*0)
lastsig=sig.loc[:cut].ffill().iloc[-1]; cv=(unit/sig).fillna(0)
flat=pd.DataFrame(np.broadcast_to((unit/lastsig).values,cv.shape),idx,names)      # constant fraction of vol: does not shrink old costs in panama units
MAXC=float(os.environ.get('MAXC','9'))
if MAXC<9: bad=(unit/chg.loc[:cut].iloc[-756:].std().fillna(lastsig))>MAXC; ok=ok&~bad.reindex(names); F={k:v.where(ok,0) for k,v in F.items()}; ncl=ok.T.groupby(cls).sum().T; nact=(ncl>0).sum(axis=1).clip(lower=1); cw=pd.DataFrame({n:1/(nact*ncl[cls[n]].clip(lower=1)) for n in names}).where(ok,0.); print('used',int((~bad).sum()),'extra',[n for n in names if not bad[n] and n not in e['chg'].columns])
def pnl(x,mult=1.,by=False):     # x in daily vols per market
    q=(x/sig).fillna(0.); held=q.shift(LAG).fillna(0.); g=held*c0
    s1=sig.shift(LAG)
    tc=(held-held.shift().fillna(0)).abs()*sig*flat + 2*held.abs()*sig*flat*roll
    n=g-mult*tc.fillna(0).mul(pre,axis=0)
    return (g,n) if by else (g.sum(axis=1),n.sum(axis=1))
def mv(Y):     # non-negative mean-variance, correlations shrunk 50%
    Y=Y[(Y!=0).any(axis=1)]; s=Y.std().replace(0,np.nan); C=.5*Y.corr().fillna(0).values+.5*np.eye(Y.shape[1]); np.fill_diagonal(C,1); mu=(Y.mean()/s).fillna(0).values
    lo=np.linalg.cholesky(C); w=nnls(lo.T,np.linalg.solve(lo,mu))[0]; w=pd.Series(w,Y.columns)/s; w=w.fillna(0); return w/w.sum() if w.sum()>0 else w
def scale(r,lagd=2,hl=60): v=(r**2).ewm(halflife=hl,min_periods=60).mean()**.5; return (.10/252**.5/v).shift(lagd)
def stats(r,a='2000',b='2026'):
    r=r[a:b].fillna(0)
    if len(r)<9: return dict(cagr=0,sh=0,dd=0)
    eq=(1+r).cumprod(); return dict(cagr=round(100*(eq.iloc[-1]**(252/len(r))-1),2),sh=round(r.mean()/r.std()*252**.5,2),dd=round(100*(1-eq/eq.cummax()).max(),1))
if __name__=='__main__':
    Yc={}
    for k in R:
        g,n=pnl(F[k]*cw,by=True); Yc[k]=n.T.groupby(cls).sum().T.astype('float32')
    years=range(1980,2027); f=pd.DataFrame(0.,idx,names); W={}
    classes=sorted(cls.unique())
    for y in years:
        past=idx.year<y; now=idx.year==y; allp=pd.DataFrame({k:Yc[k][past].sum(axis=1) for k in R}); w0=mv(allp); W[y]=w0
        for c in classes:
            m=[n for n in names if cls[n]==c]; h=pd.DataFrame({k:Yc[k].loc[past,c] for k in R})
            w1=mv(h) if (h.iloc[:,-1]!=0).sum()>500 else w0
            tot=.5*w0+.5*w1
            f.loc[now,m]=sum(tot[k]*F[k].loc[now,m] for k in R if tot[k]>0)
    f=f/ (f.abs().where(ok).mean(axis=1).expanding(250).mean().shift().replace(0,np.nan).values[:,None]); x=(f*cw).fillna(0.)
    x3=rn.rolling(3).sum(); Z=np.zeros(x.shape); inv=None; xv=x.values; okv=ok.values; rv=x3.values
    for t in range(600,len(idx)):
        if t%5==0 or inv is None:
            a=np.where(okv[t])[0]; q=np.nan_to_num(rv[t-499:t+1][:,a]); C=np.corrcoef(q.T); C=np.nan_to_num(C); C=.5*C+.5*np.eye(len(a)); np.fill_diagonal(C,1)
            lam,U=np.linalg.eigh(C); inv=(U*lam.clip(1e-6)**-.5)@U.T
        Z[t,a]=inv@xv[t,a]
    smooth=pd.DataFrame(Z,idx,names).ewm(span=5).mean()
    out={}
    for nm,pos in {'main':smooth,'plain':x}.items():
        g,n=pnl(pos); sc=scale(n); out[nm]=n*sc; out[nm+'_gross']=g*sc; out[nm+'_2x']=pnl(pos,2.)[1]*sc; out[nm+'_nocost_lag']=n*sc
    O=pd.DataFrame(out); O.to_parquet(D/f'mybook{TAG}_lag{LAG}.parquet'); smooth.astype('float32').to_parquet(D/f'mypos{TAG}_lag{LAG}.parquet'); pd.DataFrame(W).T.to_parquet(D/f'myW{TAG}.parquet')
    lab=pd.read_parquet(L/'S_main.parquet')['MAIN']
    for nm in ['main','main_gross','main_2x','plain','plain_2x']: print(nm,stats(O[nm]),'2016+',stats(O[nm],'2016')['sh'],'Apr24+',stats(O[nm],'2024-04-01')['sh'])
    print('lab',stats(lab),'2016+',stats(lab,'2016')['sh'],'Apr24+',stats(lab,'2024-04-01')['sh'],'corr with mine',round(O['main']['2000':].corr(lab['2000':]),3))
    print((100*((1+O['main']['2000':]).groupby(O.loc['2000':].index.year).prod()-1)).round(1).to_dict())
    y=pd.read_parquet(L/'Y_ext.parquet'); mine=pd.DataFrame({k:Yc[k].sum(axis=1) for k in R}); mine.to_parquet(D/f'myrules{TAG}.parquet')
    j=0 if TAG else pd.Series({k:mine[k]['1990':'2026'].corr(y[k]['1990':'2026']) for k in R}); 0 if TAG else print('rule corr with lab',j.round(2).sort_values().to_dict())
