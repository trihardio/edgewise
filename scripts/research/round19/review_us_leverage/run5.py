# like for like: the lab's January picks on my weights; and the lab's fixed rule through the lab's own fill code
import sys; sys.dont_write_bytecode=True
from checks import *
R,D=parts(); T=(R+D)/2
def picks(cost): 
    E=pd.concat([book(R*4,.8)[:'2008'],book(T*3,.6)['2009':]]); return run(E,cost=cost)['2004':]
r=picks(.0005); show('my engine, lab picks',r); print(yearly(r)); show(' 2x cost',picks(.001)); r.rename('ret').rename_axis('date').to_csv('data/A_like_for_like.csv')
for a,b in(('2004','2008'),('2009','2026')): show(f' mine {a}-{b}',r[a:b])
lab=pd.read_csv('../us_leverage/returns_leveraged_engine_A.csv',index_col=0,parse_dates=True).ret
for a,b in(('2004','2008'),('2009','2026')): show(f' lab {a}-{b}',lab[a:b])
print('daily corr',round(pd.concat([r,lab],axis=1).dropna().corr().iloc[0,1],4))
sys.path.insert(0,'../us_leverage')
from engine import weights,U,EQ
from ens import P,ibs,MAP,run_open
f=weights(P[U],pd.DataFrame({u:ibs(MAP[u][0]) for u in EQ}),P['cash']); z=run_open(f)[0]; show('lab fixed size 3, whole period',z['2004':]); show(' lab fixed 1997-2003',z['1997':'2003']); show(' lab fixed 2x cost',run_open(f,.001)[0]['2004':])
