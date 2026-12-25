"""Panic Bids as one account: idle dollars split equally over the backed coins listed that day and over fixed levels under par; the order locks its dollars. Additive on the cash, booked when sold."""
from pb1 import *
def coins(ust): return [k for k in BACKED+(['USTUSDT'] if ust else []) if (PEG/f'{k}.parquet').exists()]
def acct(levels,ust=False,minvol=0.,size=50000,cost2=False):
    B={k:load(k) for k in coins(ust)}; D=pd.date_range('2019-01-01','2026-11-30'); live=pd.DataFrame({k:(b.qv.resample('D').sum().reindex(D).fillna(0).rolling(7,min_periods=1).mean().shift(1)>minvol) for k,b in B.items()}); n=live.sum(axis=1).clip(lower=1)
    r=pd.Series(0.,D); ev=[]
    for k,b in B.items():
        b=b[(b.index>=D[0])]
        for lv in levels:
            for _,_,t,h,ret,qv,low in fills(k,lv,b=b):
                d=t.normalize()
                if d not in live.index or not live.at[d,k]: continue
                slot=1/n[d]/len(levels); part=min(1.,.1*qv/(size*slot)); x=(ret-(.002 if cost2 else 0))*slot*part; e=min(d+pd.Timedelta(hours=h),D[-1]).normalize(); r[e]+=x; ev.append((k,lv,t,x))
    return r,pd.DataFrame(ev,columns=['k','lv','t','x'])
for lab,kw in (('all levels',dict(levels=(.005,.01,.02,.03,.05,.1,.2))),('0.5 and 1%',dict(levels=(.005,.01))),('2 to 5%',dict(levels=(.02,.03,.05))),('all, UST in',dict(levels=(.005,.01,.02,.03,.05,.1,.2),ust=True)),('all, coins over $1m a day',dict(levels=(.005,.01,.02,.03,.05,.1,.2),minvol=1e6)),('all, 2x cost',dict(levels=(.005,.01,.02,.03,.05,.1,.2),cost2=True))):
    r,e=acct(**kw); print('%-26s'%lab,'a year %.2f%%'%(100*r.sum()/7.92),' '.join(f'{y%100}:{100*g.sum():+.1f}' for y,g in r.groupby(r.index.year)),'fills',len(e),'days',e.t.dt.date.nunique(),'worst %.1f%%'%(100*r.min()))
    if lab=='all levels': print('   by day, best:',[(str(a),round(100*b,2)) for a,b in e.groupby(e.t.dt.date).x.sum().sort_values().tail(6).items()])
