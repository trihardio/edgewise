"""Where in the day the dollar moves: half hours on the London clock, normal days and month ends; windows around the ECB (14:15 Frankfurt) and London (16:00) fixes."""
from fxlib import *
C=Clock(panel()); D=pd.bdate_range('2017-01-03','2026-12-10'); D=D[~D.strftime('%m-%d').isin(['12-25','01-01','12-26'])]
last=pd.Series(D,index=D).groupby([D.year,D.month]).max(); me=D.isin(last.values)
S=np.array([SIGN[c] for c in C.cols]); f=lambda v:'%+.1f/%+.1f'%st(v)[:2]
def usd(tz,a,b): return (C.at(tz,D,b)-C.at(tz,D,a))*S
print('dollar up = plus; bp / t. columns',C.cols,'basket | basket 2017-21, 2022-26')
def row(n,x,m): 
    b=x.mean(axis=1,skipna=False); print(n,' '.join(f(x[c][m]) for c in x),'|',f(b[m]),'|',f(b[m&(D.year<2022)]),f(b[m&(D.year>=2022)]))
A=np.ones(len(D),bool)
print('half hours, London clock')
hh=['%02d:%02d'%(h,m) for h in range(1,21) for m in (0,30)]
for a,b in zip(hh[:-1],hh[1:]): row(a,usd('Europe/London',a,b),A)
for nm,tz,ws in [('ECB','Europe/Berlin',[('13:00','14:15'),('13:45','14:15'),('14:15','14:45'),('14:15','15:15')]),('WMR','Europe/London',[('14:00','16:00'),('15:00','16:00'),('15:30','16:00'),('15:55','16:03'),('16:03','16:30'),('16:03','17:00'),('16:03','18:00')])]:
    for a,b in ws:
        x=usd(tz,a,b); row(nm+' '+a+'-'+b+' normal',x,~me); row(nm+' '+a+'-'+b+' month end',x,me)
