from fxlib import *
import holidays_jp as hj
C=Clock(panel()); D=pd.bdate_range('2017-01-03','2026-12-10')
print('timestamp test: biggest minute on US jobs Fridays, New York clock')
p=panel(); r=np.log(p.USDJPY_c/p.USDJPY_o).abs(); ff=[d for d in D if d.weekday()==4 and d.day<=7]
c={}
for d in ff:
    a=pd.Timestamp(d)+pd.Timedelta(hours=8); a=a.tz_localize('America/New_York').tz_convert('UTC').tz_localize(None); x=r[a:a+pd.Timedelta(minutes=59)]
    if len(x): k=int((x.idxmax()-a)/pd.Timedelta(minutes=1)); c[k]=c.get(k,0)+1
print(sorted(c.items(),key=lambda z:-z[1])[:3])
jb=[d for d in D if d not in hj.H]; J=pd.DatetimeIndex(jb)
# gotobi: 5,10,15,20,25 and month end; when it is a holiday, the business day before
s=set()
for y in range(2017,2027):
    for m in range(1,13):
        for q in [5,10,15,20,25,31]:
            e=pd.Timestamp(y,m,1)+pd.offsets.MonthEnd(0); d=min(pd.Timestamp(y,m,min(q,28 if q<28 else e.day)),e)
            k=J[J<=d]
            if len(k): s.add(k[-1])
g=np.array([d in s for d in J]); print('Tokyo days',len(J),'gotobi',g.sum())
for a,b in [('00:00','09:55'),('05:00','09:55'),('07:00','09:55'),('08:00','09:55'),('09:00','09:55'),('09:30','09:55'),('09:55','10:15'),('09:55','10:30'),('09:55','11:00'),('09:55','12:00'),('09:55','15:00')]:
    x=C.at('Asia/Tokyo',J,b).USDJPY-C.at('Asia/Tokyo',J,a).USDJPY
    f=lambda v:'%+.2f t%+.1f'%st(v)[:2]
    print('JPY',a,b,'gotobi',f(x[g]),'other',f(x[~g]),'| gotobi by half',f(x[g&(J.year<2022)]),f(x[g&(J.year>=2022)]))
