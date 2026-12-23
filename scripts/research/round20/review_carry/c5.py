"""Lab engine run as is, then: days with more than 100% of the money tied up, and exits that used tomorrow's missing bar."""
import sys, os; sys.path.insert(0, "scripts/research/round20/carry"); sys.dont_write_bytecode=True
import eng as E, roll, pickle, numpy as np, pandas as pd
g=pickle.load(open("scripts/research/round20/carry/data/grid.pkl","rb")); base,pick=roll.chain(g); tb=E.tbill()
A=roll.arrays()
nx=A["live"]; nm=A["name"]
rows=[]; r=[]; dep=[]
sg={"s7":E.simple(roll_p:=("bn","by","hl"),7),"s14":E.simple(roll_p,14),"v30":E.fit_predict(list(roll_p),30)[0]}
for y,(s,sl,h,l,sw) in pick.items():
    lg=[]; x,dp,fo=E.run(A,E.lay(A,sg[s]),tb,"2020-03-01","2026-12-21",slots=sl,hold=h,leave=l,swap=sw,log=lg)
    r.append(x[str(y)]); dep.append(dp[str(y)]); rows+=[(y,*z) for z in lg if z[2].year==y]
r=pd.concat(r); dep=pd.concat(dep); print("same as csv", float((r-base).abs().max()))
print("tied up: share of days >1.0 / >1.05 / >1.1, max, by year"); print(dep.groupby(dep.index.year).agg([lambda x:(x>1.0001).mean(),lambda x:(x>1.05).mean(),lambda x:(x>1.1).mean(),"max","mean"]).round(2).to_string(header=False))
t=pd.DataFrame(rows,columns=["y","name","a","b","net","w"]); t.to_pickle("scripts/research/round20/review_carry/data/lab_trades.pkl"); dep.to_pickle("scripts/research/round20/review_carry/data/lab_dep.pkl")
j={n:i for i,n in enumerate(nm)}; t["dead"]=[not nx[E.IDX.get_loc(b),j[n]] for n,b in zip(t.name,t.b)]
print(len(t),"trades; closed because a leg has no bar tomorrow:",int(t.dead.sum())); print(t[t.dead][["name","a","b","net","w"]].assign(a=lambda z:z.a.dt.date,b=lambda z:z.b.dt.date).round(3).to_string(index=False))
print(t[t.name.str.startswith("EVAA")].round(3).to_string(index=False)); print(t.nsmallest(5,"net").round(3).to_string(index=False))
