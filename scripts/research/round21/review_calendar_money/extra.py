"""Second data source (constant-maturity yields), pre-2002 sample, dividend tax, trade stretches."""
from rebuild import *
p,r,idx,cal,au=load(); rf=rf_daily(idx); S=signals(cal,au); n=len(idx); R=r.values; F=rf.values; m=idx.year>=2008
w=target(S,pick(ver_ret(S[:n],R,F),rf,idx),idx); W=pd.Series(w,idx)
f=pd.read_parquet(RD+'round19/us_leverage/data/fred.parquet'); f.index=pd.DatetimeIndex(f.index); print([c for c in f if 'DGS' in c],f.index[-1])
for c in ('DGS10','DGS20','DGS30'):
    if c in f:
        y=f[c].dropna(); q=(-y.diff().reindex(idx)).fillna(0); g=W*q; g=g[m]; print(c,'yield-only gain bp per yr',round(g.mean()*252*100,1),'Sharpe',round(g.mean()/g.std()*252**.5,2),'corr of dy with TLT',round(q[m].corr(r[m]),2))
dv=(p['Adj Close'].pct_change()-p.Close.pct_change()).clip(lower=0); dv=dv.where(dv>.0005,0)
print('dividend a year',round(dv[m].sum()/19*100,2),'% ; received long',round((dv*W.clip(lower=0))[m].sum()/19*100,2),'paid short',round((dv*-W.clip(upper=0))[m].sum()/19*100,2))
x,_=account(w[m],R[m],F[m]); ex=pd.Series(x,idx[m])-rf[m]; s=np.sign(W[m]); g=(s!=s.shift()).cumsum(); t=ex.groupby(g).sum()[s.groupby(g).first()!=0]
print('stretches',len(t),'win',round((t>0).mean(),3),'avg %',round(t.mean()*100,2),'t',round(t.mean()/t.std()*len(t)**.5,2))
print('longs avg weight',round(W[m][W[m]>0].mean(),2),'days in market',round((W[m]!=0).mean(),2))
