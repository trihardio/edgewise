"""Every pair around every fix, by kind of day, 2001-16 (HistData) and 2017-26 (LSE or HistData to March 2025). bp / t, sign: pair rises."""
from fxlib import *; from jpcal import *
import gc
ps=[p for p in 'usdjpy eurjpy audjpy gbpjpy eurusd gbpusd audusd usdchf usdcad nzdusd xauusd'.split() if (H/f'data/h_{p}.parquet').exists()]
f=lambda v:'%+5.1f/%+4.1f'%st(v)[:2]
B=pd.bdate_range('2001-01-04','2025-03-20'); B=B[~B.strftime('%m-%d').isin(['12-25','01-01','12-26'])]
J=bank_days('2001-01-04','2025-03-20'); g=(gotobi(J)>0).values
me=B.isin(pd.Series(B,index=B).groupby([B.year,B.month]).max().values); fr=B.weekday==4
T1=[('08:00','09:55'),('09:55','10:15'),('09:55','12:00')]
T2=[('Europe/Berlin','13:15','14:15'),('Europe/Berlin','14:15','15:15'),('Europe/London','14:00','16:00'),('Europe/London','16:03','16:33'),('Europe/London','16:03','18:00'),('Europe/London','14:00','15:00'),('Europe/London','15:00','15:30'),('Europe/London','08:30','10:30'),('Europe/London','10:30','11:00')]
for p in ps:
    C=Clock(hist(p)); c=p.upper(); L=['%-7s'%p]
    for a,b in T1:
        x=C.at('Asia/Tokyo',J,b)[c]-C.at('Asia/Tokyo',J,a)[c]; L.append(f'T{a}-{b} pay '+f(x[g&(J.year<2017)])+' '+f(x[g&(J.year>=2017)])+' oth '+f(x[~g]))
    print(' | '.join(L))
    for z,a,b in T2:
        x=C.at(z,B,b)[c]-C.at(z,B,a)[c]; print('   ',z[7:],a,b,'month end',f(x[me&(B.year<2013)]),f(x[me&(B.year>=2013)]),'other',f(x[~me&(B.year<2013)]),f(x[~me&(B.year>=2013)]))
    del C; gc.collect()
