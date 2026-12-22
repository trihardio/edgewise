import pandas as pd,numpy as np
L='../macro/data/'
S=lambda r:round(r.mean()/r.std()*252**.5,2)
def cg(r): return round(100*((1+r).prod()**(252/len(r))-1),1)
m=pd.read_parquet('data/mybook_base_lag2.parquet').main['2000':].fillna(0); w=pd.read_parquet('data/mybook_wide_lag2.parquet').main['2000':'2024-03-28'].fillna(0)
lab=pd.read_csv('../macro/returns_trend_carry_vol10.csv',index_col=0,parse_dates=True).ret['2000':]
lo=pd.read_parquet('data/mybook_long_lag2.parquet').main['2000':].fillna(0)
print('to Mar24: base',S(m[:'2024-03-28']),'wide',S(w),cg(w),'| 2016-Mar24 base',S(m['2016':'2024-03-28']),'wide',S(w['2016':]))
day=pd.read_parquet(L+'day.parquet').index
x=pd.read_parquet(L+'x_rates.parquet'); bill=(x.DTB3.reindex(m.index).ffill()/100/252)
etf=pd.read_parquet(L+'etf.parquet'); etf=etf[etf['Close|SPY'].notna()]; spy=etf['Adj Close|SPY'].reindex(m.index).ffill().pct_change()-bill; tlt=-6.0*x.DGS10.reindex(m.index).ffill().diff()/100+(x.DGS10.reindex(m.index).ffill().shift()/100-x.DTB3.reindex(m.index).ffill()/100)/252
gld=etf['Adj Close|GLD'].reindex(m.index).ffill().pct_change()-bill
for nm,r in [('mine',m),('lab',lab.reindex(m.index).fillna(0))]:
  for a in ['2000','2016']:
    d=pd.concat([r,spy,tlt,lo],axis=1).fillna(0)[a:].rolling(5).sum().iloc[4::5]; y=d.iloc[:,0].values
    for cols,t in [([1,2],'SPY,10y'),([1,2,3],'SPY,10y,long-all')]:
        X=np.c_[np.ones(len(d)),d.iloc[:,cols].values]; b,_,_,_=np.linalg.lstsq(X,y,rcond=None); e=y-X@b; se=(e.var()*np.linalg.inv(X.T@X)[0,0])**.5
        print(nm,a,t,'alpha %/yr',round(b[0]*5040,1),'t',round(b[0]/se,1),'betas',b[1:].round(2))
print('long-all by itself',S(lo),S(lo['2016':]))
by=lambda r:(1+r).groupby(r.index.year).prod()-1
print('best-10 days share of total sum',round(m.nlargest(10).sum()/m.sum(),2),'worst day',round(m.min()*100,1), 'drop best yr S',S(m[m.index.year!=by(m).idxmax()]))
# block bootstrap of Sharpe 2016+
rng=np.random.default_rng(1); 
for a in ['2000','2016','2024-04']:
    v=lab[a:].values; n=len(v); bs=[(lambda q:q.mean()/q.std()*252**.5)(np.concatenate([v[i:i+60] for i in rng.integers(0,n-60,n//60)])) for _ in range(2000)]; print('lab Sharpe 90% CI from',a,np.percentile(bs,[5,95]).round(2))
