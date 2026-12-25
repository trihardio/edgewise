"""Gold in the Shanghai morning: windows, placebo on days the Shanghai exchanges are shut, and what the night before does."""
from fxlib import *
import sys; sys.path.insert(0,str(H.parents[1]/'round22/picks_commodities'))
h=hist('xauusd'); c='XAUUSD'; s=h[c+'_o'].dropna(); s=s[(np.log(s/s.rolling(31,center=True,min_periods=1).median())).abs()<.015]; C=Clock(s.to_frame()); D=pd.bdate_range('2009-03-20','2025-03-19')
g=lambda t,k=0:C.at('Asia/Shanghai',D,t,k)[c]; f=lambda v:'%+5.1f/%+4.1f(%d)'%st(v)
cn=pd.read_pickle(H.parents[1]/'round22/picks_commodities/data/cn_panel.pkl')
def idx(o):
    if isinstance(o,(pd.DataFrame,pd.Series)): return o.index
    for v in (o.values() if isinstance(o,dict) else o):
        i=idx(v) if isinstance(v,(dict,list,tuple,pd.DataFrame,pd.Series)) else None
        if i is not None and isinstance(i,pd.DatetimeIndex): return i
op=D.isin(idx(cn).normalize()); print('Shanghai open days',op.sum(),'shut',(~op).sum(),'first',idx(cn)[0]); ok=D>=max(D[0],idx(cn)[0]); yr=D.year
P=[(2009,2012),(2013,2017),(2018,2021),(2022,2025)]
for a,b in (('08:00','09:00'),('08:55','09:30'),('09:00','10:00'),('09:00','11:00'),('10:00','11:00'),('10:00','10:20'),('10:20','11:00'),('09:00','11:30'),('13:00','14:20'),('13:00','15:00'),('09:00','15:00'),('20:00','23:00'),('21:00','23:00')):
    v=g(b)-g(a); print(a,b,'open',f(v[op&ok]),'SHUT',f(v[~op&ok]),'|',' '.join('%+.1f'%(1e4*v[op&(yr>=p)&(yr<=q)].mean()) for p,q in P))
v=g('11:00')-g('09:00'); pre=g('08:55')-g('15:00',-1); pre=pre.where(D.dayofweek!=0,g('08:55')-g('15:00',-3)); w=op&ok
for n,m in (('night fell >0.5%',pre<-.005),('fell',(pre<0)&(pre>-.005)),('rose',(pre>0)&(pre<.005)),('rose >0.5%',pre>.005)): print(n,f(v[w&m.values]),'2018-25',f(v[w&m.values&(yr>=2018)]))
print('weekday',[f(v[w&(D.dayofweek==k)]) for k in range(5)]); print('month',[f'{k}:{1e4*v[w&(D.month==k)].mean():+.1f}' for k in range(1,13)])
print('by year',' '.join(f'{y%100:02d}:{1e4*v[w&(yr==y)].mean():+.1f}' for y in range(2009,2026)))
