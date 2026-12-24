"""Faults in the lab's arrays: split-adjusted price used as the price of the day, and sales used before their notice."""
import sys; sys.path.insert(0,'../monthly_sales'); import numpy as np,pandas as pd,sim as LS
d=LS.load(); f=np.full(d.O.shape,np.nan)
for m in range(d.M):
    s=d.sigix[m]
    if s+1<d.T and np.isfinite(d.C0[m]).any(): f[s+1]=d.C0[m]/d.RC[s]
f=pd.DataFrame(f).ffill().fillna(1).values; np.save('data/lab_rawfactor.npy',f.astype('f4'))
liq=np.isfinite(d.V)&(d.V>=1e7)
print('share of liquid name-months where the lab price is off the real price of that day by >5%')
for Y in range(2013,2027):
    ms=[m for m in range(d.M) if d.months[m][:4]==str(Y) and d.entix[m]<d.T]; a=np.concatenate([f[d.entix[m]][liq[m]] for m in ms]); print(Y,round((np.abs(a-1)>.05).mean(),3),'too low >20%',round((a>1.2).mean(),3),end=' | ')
print()
b=d.buy.astype(float); late=(b>=0)&(b>d.entix[:,None]); ok=np.isfinite(d.sue)&(d.V>=1e7)
print('late stamps (after the entry open) among eligible, by year',{Y:int((late&ok)[[m for m in range(d.M) if d.months[m][:4]==str(Y)]].sum()) for Y in range(2013,2027)})
print('same entry day but after 08:30?', int(((b==d.entix[:,None]+1)&ok).sum()))
i=list(d.codes).index('7610'); ix=[np.searchsorted(d.days,np.datetime64(x)) for x in('2025-07-01','2025-11-11','2026-01-12','2026-03-11','2026-06-11','2026-10-12','2026-12-14')]; print('7610',[(str(d.days[k]),float(d.RO[k,i]),round(float(d.RO[k,i]*f[k,i]),1)) for k in ix])
pe=d.pe; print('TWSE pe missing share among liquid',np.isnan(pe[(d.board==0)&liq]).mean().round(3),'zero',(pe[(d.board==0)&liq]==0).mean().round(3))
flat=(d.RO[1:]==d.RC[1:])&(d.RC[1:]==d.RC[:-1]); L=np.vstack([np.zeros((1,d.N),bool),flat]); print('flat stale bars share',{Y:round(float(L[d.y==Y].mean()),4) for Y in range(2013,2027,3)})
