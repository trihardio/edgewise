"""Tokyo bank days from the law (2000 to 2027) and the 'gotobi' pay days: 5, 10, 15, 20, 25 and month end, moved to the bank day before when closed."""
import pandas as pd
from holidays_jp import H as LISTED
T=pd.Timestamp; D1=pd.Timedelta(days=1)
def mon(y,m,n): 
    d=T(y,m,1); return d+pd.Timedelta(days=(7-d.weekday())%7+7*(n-1))
def year(y):
    e=y-1980; sp=int(20.8431+0.242194*e-e//4); au=int(23.2488+0.242194*e-e//4)
    h={T(y,1,1),mon(y,1,2),T(y,2,11),T(y,3,sp),T(y,4,29),T(y,5,3),T(y,5,5),T(y,9,au),T(y,11,3),T(y,11,23)}
    if y>=2007: h.add(T(y,5,4))
    if y>=2020: h.add(T(y,2,23))
    elif y<=2018: h.add(T(y,12,23))
    h.add(mon(y,7,3) if y>=2003 else T(y,7,20)); h.add(mon(y,9,3) if y>=2003 else T(y,9,15)); h.add(mon(y,10,2))
    if y>=2016: h.add(T(y,8,11))
    x=set(h)
    for d in sorted(h):
        if d.weekday()==6:
            k=d+D1
            while k in x: k+=D1
            if y>=2007 or k==d+D1: x.add(k)
    for d in list(x):
        if d+2*D1 in x and d+D1 not in x and (d+D1).weekday()!=6: x.add(d+D1)
    return x|{T(y,1,2),T(y,1,3),T(y,12,31)}
LAW={y:year(y) for y in range(2000,2017)}
def bank_days(a,b):
    H=set(LISTED).union(*LAW.values()); return pd.DatetimeIndex([d for d in pd.bdate_range(a,b) if d not in H])
def gotobi(J,qs=(5,10,15,20,25,31)):
    s={}
    for y in range(J[0].year,J[-1].year+1):
        for m in range(1,13):
            e=T(y,m,1)+pd.offsets.MonthEnd(0)
            for q in qs:
                k=J[J<=min(T(y,m,min(q,e.day)),e)]
                if len(k) and k[-1]>=T(y,m,1): s[k[-1]]=q
    return pd.Series([s.get(d,0) for d in J],index=J)
if __name__=='__main__':
    for y in (2017,2018):
        a={d for d in year(y) if d.weekday()<5}; b={d for d in LISTED if d.year==y and d.weekday()<5}; print(y,'law against list',sorted(a^b))
