import sys; sys.path.insert(0,str(__import__("pathlib").Path(__file__).resolve().parents[1]))
from b1 import *
x=load(); P=Pan("2019-12-01"); c=pd.DataFrame(P.ret,P.idx,P.coin); c=c.loc[:,~c.columns.duplicated()]
k=x[x.coin.isin(P.coin)&(x.day>="2022-01-01")].groupby(["day","coin"]).amt.agg(lambda a:a[a>0].sum()/a.abs().sum()).rename("longshare").reset_index(); k["ret"]=[c.at[d,q] if d in c.index else np.nan for d,q in zip(k.day,k.coin)]; k=k.dropna(); print("coin-days",len(k),"coins",k.coin.nunique(),"rank corr of the forced-long share with that day's return",round(k.longshare.rank().corr(k.ret.rank()),2),"mean return when mostly longs were forced",round(100*k[k.longshare>.8].ret.mean(),2),"mostly shorts",round(100*k[k.longshare<.2].ret.mean(),2))
