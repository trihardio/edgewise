"""Leveraged commodity funds must trade at the settlement minute (oil 14:30, silver 13:25, gold 13:30 New York) in the direction of the day. Does the last half hour follow the day, and is it given back? bp / t (days), 2010 to March 2025."""
from fxlib import *; import gc
f=lambda v:'%+5.1f/%+4.1f(%d)'%st(v)
for m,cl in (('wtiusd','14:30'),('bcousd','14:30'),('xagusd','13:25'),('xauusd','13:30')):
    h=hist(m); c=m.upper()+'_o'; s=h[c].dropna(); s=s[(np.log(s/s.rolling(31,center=True,min_periods=1).median())).abs()<.03]; C=Clock(s.to_frame()); D=pd.bdate_range(max(s.index[0],pd.Timestamp('2010-06-01')).normalize(),s.index[-1].normalize())
    H0=int(cl[:2])*60+int(cl[3:]); g=lambda k:C.at('America/New_York',D,'%02d:%02d'%((H0+k)//60,(H0+k)%60))[m.upper()]
    P={k:g(k) for k in (-60,-30,-15,-5,-2,0,2,5,15,30,60,120)}; pc=P[0].shift(1); r=P[-30]-pc; r2=P[-2]-pc; yr=D.year; sg=np.sign(r); s2=np.sign(r2)
    print(m,D[0].date(),D[-1].date(),'days',int(r.notna().sum()))
    for lab,k in (('all',r.abs()>0),('>1.5%',r.abs()>.015),('>3%',r.abs()>.03),('>3% up',r>.03),('>3% down',r<-.03)):
        w=lambda a,b,sgn: (sgn*(P[b]-P[a]))[k]; q=lambda a,b,sgn:f(w(a,b,sgn))+' '+f(w(a,b,sgn)[D[k].year>=2018])
        print('  ',lab,'-30 to 0:',q(-30,0,sg),'| -5 to 0:',q(-5,0,sg),'| after 2 to 30:',q(2,30,s2),'| 2 to 120:',q(2,120,s2))
    del C,h; gc.collect()
