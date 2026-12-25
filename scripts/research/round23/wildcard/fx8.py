"""Which pay days are strong? Features known before the trade; ridge on earlier years only."""
from fxlib import *; from jpcal import *
import fx6
P=fx6.P; J=P.index; go=gotobi(J); K=fx6.K; yr=J.year.values; g=go.values>0
f=lambda v:'%+5.1f/%+4.1f'%st(v)[:2]+'(%d)'%st(v)[2]
up=(P['09:54']-P['08:00']); dn=-(P['10:20']-P['09:55']); late=-(P['12:00']-P['09:55'])
nxt=pd.Series(J,index=J).shift(-1); gap=((nxt-J.to_series()).dt.days.fillna(1)).values    # days to the next bank day
raw=np.array([ (min(q,pd.Timestamp(d).days_in_month)) for q,d in zip(go,J)]); moved=g&(J.day.values!=raw)
pre=(P['08:00']-P['06:00']); run=(P['09:50']-P['08:00']); five=(P['08:00']-P['08:00'].shift(5)); vol=(P['08:00'].diff().rolling(40).std().shift(0))
qv=vol.rank(pct=True)
def show(n,mask): print('%-30s'%n,'up',f(up[g&mask]),'fall20',f(dn[g&mask]),'fall noon',f(late[g&mask]),'| since 2017 up',f(up[g&mask&(yr>=2017)]),'fall20',f(dn[g&mask&(yr>=2017)]))
for q in (5,10,15,20,25,31): show(f'day {q}',go.values==q)
show('moved forward',moved); show('not moved',~moved)
for k in range(5): show(f'weekday {k}',J.weekday==k)
show('long weekend follows',gap>=4); show('2 to 3 days follow',gap==3); show('next day',gap==1)
for a,b in ((0,.33),(.33,.67),(.67,1)): show(f'vol {a}-{b}',((qv>a)&(qv<=b)).values)
for a,b in ((-99,-.0020),(-.0020,.0020),(.0020,99)): show(f'rise to 9:50 {a}',((run>a)&(run<=b)).values)
s=np.sign(run); show('rise to 9:50 > 0',(run>0).values); show('rise < 0',(run<0).values)
show('yen fell 5 days',(five>0).values); show('yen rose 5 days',(five<0).values)
for mo in (3,6,9,12): show(f'month {mo}',J.month==mo)
