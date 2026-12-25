"""Fresh years 2001-2016: the Tokyo fix on pay days, by year; clock check of the second source against the first."""
from fxlib import *; from jpcal import *
h=hist('usdjpy')
a=panel()[['USDJPY_c']].iloc[:,0]; r=np.log(a['2019-03-04':'2019-03-29']).diff(); q=np.log(h.USDJPY_c['2019-02-28':'2019-04-02']).diff()
for m in ('2019-03','2019-07','2005','2012'):
    if m[:4]=='2019':
        r=np.log(a[m]).diff(); q=np.log(h.USDJPY_c[m]).diff(); print(m,'correlation by minutes of shift',{k:round(r.corr(q.shift(k)),2) for k in (-61,-60,-59,-1,0,1,59,60,61)})
C=Clock(h); J=bank_days('2001-01-04','2025-03-20'); g=gotobi(J)
P={t:C.at('Asia/Tokyo',J,t).USDJPY for t in ('08:00','09:00','09:55','10:15','12:00')}
f=lambda v:'%+.2f t%+.1f n%d'%st(v)
G=(g>0).values
for a,b in [('08:00','09:55'),('09:00','09:55'),('09:55','10:15'),('09:55','12:00')]:
    x=P[b]-P[a]; print(a,b,'pay',f(x[G]),'other',f(x[~G]),'| 2001-08 pay',f(x[G&(J.year<2009)]),'| 2009-16 pay',f(x[G&(J.year>=2009)&(J.year<2017)]),'other',f(x[~G&(J.year<2017)]))
up=P['09:55']-P['08:00']; dn=-(P['12:00']-P['09:55']); dd=-(P['10:15']-P['09:55'])
print('year: pay-day rise to the fix, fall 20 min, fall to noon | other days')
for y in range(2001,2026):
    m=J.year==y; print(y,*['%+.1f'%(1e4*z[m&G].mean()) for z in (up,dd,dn)],'|',*['%+.1f'%(1e4*z[m&~G].mean()) for z in (up,dd,dn)])
print('by pay day number (rise, fall 20m)'); 
for k in (5,10,15,20,25,31): print(k,f(up[g==k]),f(dd[g==k]))
print('by weekday, pay days',[f(up[G&(J.weekday==k)]) for k in range(5)])
