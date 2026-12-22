"""Map part 2: the equal-weight liquid tier (close to close, one-day lag) by regime, breadth, calendar; momentum payoff by regime."""
from lib import *
m=load(); f=feats(m); Cf=m["Cf"]; idx=Cf.index; r=m["ret"]
U=m["liq"].shift(1).fillna(False).astype(bool)
u=r.where(U).mean(axis=1); u=u[idx>="2005-01-01"]           # daily EW return, members known the day before
med=r.where(U).median(axis=1)[u.index]
o=odd(u.index)
def line(n,k):
    k=pd.Series(k,index=idx).shift(2).reindex(u.index).fillna(False).astype(bool)   # known at close t-2, bought close t-1, earns t
    out=[n,round(k.mean(),2)]
    for s in (o,~o):
        a=u[k&s]; b=u[~k&s]; out+= [round(245*100*a.mean(),1), round(245*100*b.mean(),1), round((a.mean()-b.mean())/np.sqrt(a.var()/len(a)+b.var()/len(b)),2)]
    return out
br=m["br50"]; rows=[line("bull",m["bull"]),line("x200",m["x200"])]
for c in (.3,.4,.5,.6,.7): rows.append(line(f"br50>{c}",br>c))
rows.append(line("br50 rising 10d",br>br.shift(10)))
rows.append(line("x mom21>0",m["X"].pct_change(21)>0)); rows.append(line("x mom63>0",m["X"].pct_change(63)>0)); rows.append(line("x mom252>0",m["X"].pct_change(252)>0))
rows.append(line("bull&br>.5",m["bull"]&(br>.5))); rows.append(line("bull|br>.5",m["bull"]|(br>.5)))
xv=m["X"].pct_change().rolling(20).std(); rows.append(line("IHSG vol20<median250",xv<xv.rolling(250).median()))
print("EW liquid tier, % a year (arithmetic): on / off / t, odd then even"); print(pd.DataFrame(rows,columns="rule share on_o off_o t_o on_e off_e t_e".split()).to_string(index=False))
# calendar
g=u.groupby(u.index.to_period("M")); pos=g.cumcount(); rem=g.cumcount(ascending=False)
print("\nturn of month: day pos mean %/day (count from start 0.. / from end)"); 
print("first",[round(100*u[pos==i].mean(),2) for i in range(6)],"last",[round(100*u[rem==i].mean(),2) for i in range(6)],"rest",round(100*u[(pos>5)&(rem>5)].mean(),3))
mm=(1+u).groupby(u.index.to_period("M")).prod()-1
print("month mean%, share>0"); print(pd.DataFrame({"m":100*mm.groupby(mm.index.month).mean(),"med":100*mm.groupby(mm.index.month).median(),"pos":(mm>0).groupby(mm.index.month).mean()}).round(1).T.to_string())
print("dow",(100*u.groupby(u.index.dayofweek).mean()).round(2).to_dict())
