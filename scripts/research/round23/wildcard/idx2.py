"""Tokyo's known forced trades at the close: index funds buy futures for the coming dividend on the last day with dividend (end of March and September), index ETFs sell for their payout on 8 and 10 July. Nikkei CFD, 2011 to 2025, bp."""
from fxlib import *; from jpcal import *
h=hist('jpxjpy'); c='JPXJPY'; C=Clock(h[[c+'_o']]); J=bank_days('2011-01-04','2025-03-19'); JJ=J.append(bank_days('2025-03-20','2025-12-31'))
def g(t,s=0):
    x=C.at('Asia/Tokyo',J,t)[c]; m=int(t[:2])*60+int(t[3:])+30; return x.where(J<'2024-11-05',C.at('Asia/Tokyo',J,'%02d:%02d'%(m//60,m%60))[c]) if t>'14:00' else x
ca=g('14:59'); a=g('14:30'); b=g('14:01'); o=C.at('Asia/Tokyo',J,'09:01')[c]; W={'last hour':ca-b,'last 30m':ca-a,'day':ca-ca.shift(1),'next night+30m':C.at('Asia/Tokyo',J,'09:30')[c].shift(-1)-ca,'next day':ca.shift(-1)-ca}
def ev(name,ds):
    m=J.isin(ds); print(name,m.sum(),' '.join(f'{k} %+.0f/%+.1f med %+.0f'%(*st(v[m])[:2],1e4*v[m].median()) for k,v in W.items()))
def cum(y,m):
    k=JJ[(JJ.year==y)&(JJ.month==m)]; n=2 if pd.Timestamp(y,m,1)>=pd.Timestamp('2019-07-16') else 3; return k[-1-n]
def near(y,m,d): return JJ[JJ<=pd.Timestamp(y,m,d)][-1]
Y=range(2011,2025)
ev('March cum day',[cum(y,3) for y in Y]); ev('Sept cum day',[cum(y,9) for y in Y]); ev('8 July',[near(y,7,8) for y in Y]); ev('10 July',[near(y,7,10) for y in Y]); ev('July both',[near(y,7,d) for y in Y for d in (8,10)]); ev('all days',J)
