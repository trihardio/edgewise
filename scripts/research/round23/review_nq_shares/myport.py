"""My day-half returns in round 22's account simulator through the lab's adapter (port.py, read, not changed)."""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
H=Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/"nq_shares"))
from port import *
HH=Path(__file__).resolve().parent
R,R2,T,D=M.data(); f=pd.read_csv(M.R22/"review_us_books_2/returns_filing_drift_fresh_hedged_rebuilt.csv"); v=pd.Series(np.load(M.R22/"review_us_books_2/data/fd1.npz")["l_vL"][-len(f):],pd.to_datetime(f.iloc[:,0]))
rd=lambda n: pd.read_csv(n,index_col=0,parse_dates=True).ret; rows=[]
S={"lab":(HH.parent/"nq_shares/data/r_day_13500.csv",HH.parent/"nq_shares/data/r_day_13500_x2.csv"),"mine":(HH/"data/day_mine.csv",HH/"data/day_mine_x2.csv"),"mine, lab reading":(HH/"data/day_lab_reading.csv",HH/"data/day_lab_reading_x2.csv")}
z=rd(S["mine"][0])*0; z.to_csv(HH/"data/zero.csv"); S["zero return (control)"]=(HH/"data/zero.csv",)*2
for a,acc in ACC.items():
    w,m=plain_alloc(R,2027,M.N6,*acc); used=w["engineA"]/m["us"]*.9+w[M.FN]/m["us"]*v*.8; books=[]
    print(a,"us money",round(m["us"],3),"engineA",round(w["engineA"],3),"filing",round(w[M.FN],3),"margin used mean/max",round(float(used.mean()),2),round(float(used.max()),2))
    for n,(p1,p2) in S.items():
        q=[rd(p) for p in (p1,p2)]; room=((1-used)/.30).clip(0,1).reindex(q[0].index).ffill().fillna(1.)
        for i in (0,1): x=q[i]*room; x.index.name="date"; x.rename("ret").to_csv(HH/f"data/tmp{i}.csv")
        R,R2,T,D=add(R,R2,T,D,n,HH/"data/tmp0.csv",HH/"data/tmp1.csv",True); books.append((n,[],{n:1.})); print("  plan of",n,round(100*T.loc[n,"plan"],1),"mean",round(100*T.loc[n,"mean"],1),"cut days",round(100*float((room<1).mean()),1))
    t,_=compare(books,R,R2,T,D,(1.,),{a:acc}); rows.append(t)
t=pd.concat(rows); t.to_csv(HH/"data/myport.csv",index=False); print(t[["account","book","yr","sr","dd","plan","fall","bad","added","gain","t"]].to_string(index=False))
