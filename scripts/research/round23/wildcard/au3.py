"""Metals in the Shanghai morning on open days and on Chinese holidays, by period; 2009 to mid 2018 holidays were never looked at."""
from aulib import *; from jpcal import *
f=lambda v:'%+5.1f/%+4.1f(%d)'%st(v); op_=sse(); D=pd.bdate_range('2009-03-20','2026-12-22'); D=D[~D.strftime('%m-%d').isin(['12-25','01-01'])]; op=D.isin(op_); yr=D.year
print('open',op.sum(),'shut',(~op).sum())
a=metal('XAU'); l=pd.read_parquet(H/'data/lse_XAU.parquet'); h=hist('XAUUSD')['XAUUSD_o']; i=pd.DatetimeIndex(l['time']); i=i.tz_convert('UTC').tz_localize(None) if i.tz is not None else i; q=pd.Series(l['open'].values.astype(float),i); j=q.index.intersection(h.index); j=j[(j>'2025-03-03')&(j<'2025-03-20')]
print('clock check, March 2025, LSE against HistData: correlation of 5-minute moves %.2f, one hour off %.2f'%(np.log(q[j]).diff().corr(np.log(h[j]).diff()),np.log(q[j]).diff().corr(np.log(h[j]).diff().shift(12))),'rows',len(l),str(i.min())[:10],str(i.max())[:10])
for m in ():
    C=Clock(metal(m)); g=lambda t,k=0:C.at('Asia/Shanghai',D,t,k)[m+'USD']
    print(m); 
    for x,y in (('07:00','09:00'),('08:00','09:00'),('09:00','10:00'),('10:00','11:00'),('11:00','12:00'),('12:00','13:30'),('13:30','15:00'),('15:00','20:00'),('09:00','11:00'),('09:00','11:30'),('08:30','11:30'),('09:00','15:00'),('08:00','23:00')):
        v=g(y)-g(x); print(x,y,'open 09-18.5',f(v[op&(D<'2018-05-16')]),'open since',f(v[op&(D>='2018-05-16')]),'2025.3 on',f(v[op&(D>='2025-03-21')]),'| SHUT 09-18.5',f(v[~op&(D<'2018-05-16')]),'since',f(v[~op&(D>='2018-05-16')]),'25.3 on',f(v[~op&(D>='2025-03-21')]))
    v=g('11:00')-g('09:00'); print('by year open',' '.join(f'{y%100:02d}:{1e4*v[op&(yr==y)].mean():+.1f}' for y in range(2009,2027))); print('by year shut',' '.join(f'{y%100:02d}:{1e4*v[~op&(yr==y)].mean():+.1f}({int((~op&(yr==y)).sum())})' for y in range(2009,2027)))
# Tokyo holidays: does the dollar/yen still move at 09:55?
P=pd.concat([hist('usdjpy')[:'2017-01-01 23:00'],panel()[['USDJPY_o','USDJPY_c']].dropna()['2017-01-01 23:01':]]).sort_index(); C=Clock(P); B=pd.bdate_range('2001-01-04','2026-12-10'); B=B[~B.strftime('%m-%d').isin(['12-25','01-01'])]; J=bank_days('2001-01-04','2026-12-10'); no=~B.isin(J); k=lambda t:C.at('Asia/Tokyo',B,t).USDJPY
print('yen, Tokyo shut: 08:00-09:55',f((k('09:55')-k('08:00'))[no]),'09:55-10:20',f((k('10:20')-k('09:55'))[no]),'| open: ',f((k('09:55')-k('08:00'))[~no]),f((k('10:20')-k('09:55'))[~no]))
