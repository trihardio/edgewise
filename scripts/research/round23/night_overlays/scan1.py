"""All reviewed return files of rounds 19 to 23 that are not coins or IDX: which are unlinked with SPY and earn over bills since 2016 and since 2022?"""
import sys; sys.dont_write_bytecode=True
from look1 import *
q=np.load(R/"round21/review_filing_drift_2/data/ev.npz"); days=pd.to_datetime(np.load(R/"round19/us_factory/data/meta.npz")["days"]); spy=pd.Series(q["spy"],days); o=[]
for rn in ("round19","round20","round21","round22","round23"):
    for p in sorted((R/rn).glob("*/returns_*.csv")):
        try: s=rd(p.relative_to(R))
        except Exception: continue
        if (s.index.dayofweek>4).mean()>.05 or s.index[-1]<pd.Timestamp("2025-06-01") or s.index[0]>pd.Timestamp("2022-06-01"): continue
        s=s["2016":].reindex(days[days>=max(s.index[0],pd.Timestamp("2016-01-01"))]).fillna(0)[:s.index[-1]]; e=s-b.reindex(s.index,method="ffill")/252; w=pd.concat([e,spy.reindex(s.index)],axis=1).rolling(5).sum().dropna(); z=e["2022":]
        o.append((str(p.relative_to(R)).replace("/returns_","/").replace(".csv","").replace("round","r"),round(252e2*e.mean(),1),round(252e2*z.mean(),1),round(e.mean()/e.std()*252**.5,2),round(z.mean()/z.std()*252**.5,2),round(w.iloc[:,0].corr(w.iloc[:,1]),2)))
t=pd.DataFrame(o,columns="f y16 y22 sr16 sr22 spy".split()); t.to_csv(H/"data/scan1.csv",index=False); x=t[(t.spy.abs()<.3)&(t.sr22>.45)&(t.y22>3)].sort_values("sr22",ascending=False); print(len(t),len(x)); print(x.to_string(index=False))
