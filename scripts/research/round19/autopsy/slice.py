import pandas as pd, numpy as np, sys
t=pd.read_csv('data/trades.csv')
s=np.where(t.side=='long',1,-1)
t['day']=pd.to_datetime(t.opened,unit='s').dt.date
t['hold_h']=(t.closed-t.opened)/3600
t['stop_pct']=(t.entry-t.stop0).abs()/t.entry*100
t['not']=t.qty*t.entry
t['gross']=t.pnl+t.fee+t.funding.fillna(0)
t['week']=pd.to_datetime(t.opened,unit='s').dt.isocalendar().week
t['late']=t.day
def g(d,k):
    x=d.groupby(k,dropna=False).agg(n=('pnl','size'),days=('day','nunique'),win=('pnl',lambda v:(v>0).mean()),pnl=('pnl','sum'),gross=('gross','sum'),fee=('fee','sum'),r=('r','mean'),rmed=('r','median'))
    return x.round(2).to_string()
if __name__=='__main__':
    m=sys.argv[1]; d=t[t.mkt==m]
    for k in sys.argv[2].split(','): print(g(d,k.split('+'))); print()
