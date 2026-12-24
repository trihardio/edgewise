"""Thrown Out: the checks. Dead names from the lab's panel, neighbours of 125, other start of the fill, without 2026, overlap, control group, equal risk."""
from thrown import *
L=Path(__file__).parents[1]/"ndx_rules/data"
x=events(0); e=evtest(x); lb=pd.read_parquet(L/"drop.parquet"); lb=lb[lb.kind!="annual"]
# four dead names: the lab's figure (difference of products; mine is a ratio, close enough for four names)
full=e.copy()
for t_ in ("STRZA","GOLD","ENDP","DISH"):
    for H in (20,60,125,250): full.loc[full.tk==t_,H]=float(lb.loc[lb.t==t_,f"h{H}"].iloc[0])
def show(f,tag):
    for H in (125,): g=f.groupby("date")[H].mean().dropna(); a=f[H].dropna(); print(f"{tag:40s} names {len(a)} mean {100*a.mean():+.1f} median {100*a.median():+.1f} up {100*(a>0).mean():.0f}% | dates {len(g)} {100*g.mean():+.1f}% t{t(g)[0]:.1f}")
show(e,"priced by Yahoo"); show(full,"with the four dead names"); show(full[full.date<"2026"],"  before 2026"); show(full[full.date<"2025-05"],"  before May 2025"); show(full[~full.tk.isin(["TEAM"])],"  without TEAM"); show(full[full.date>="2017"],"  2017 on"); show(full[(full.date<"2020")],"  2012-19")
# overlap: one number per half year
h=full.assign(p=full.date.dt.year*2+(full.date.dt.month>6)).groupby("p")[125].mean().dropna(); print("one number per half-year:",len(h),"mean %.1f t %.2f"%(100*h.mean(),t(h)[0]))
print("hold: ",end=""); Hs=(5,10,20,40,60,80,100,110,125,140,160,180,200,220,250); g=evtest(x,Hs); 
for H in Hs: k=g.groupby("date")[H].mean(); b=g[g.date<"2026"].groupby("date")[H].mean(); print(f"{H}:{100*k.mean():+.0f}(t{t(k)[0]:.1f}; to 2025 {100*b.mean():+.0f} t{t(b)[0]:.1f})",end=" ")
print()
q=Q.c.pct_change().reindex(CAL).fillna(0); irx=pd.read_parquet(D/"px"/"BIL.parquet"); bil=irx.adj_close.pct_change().reindex(CAL).fillna(0)
def line_(r,tag):
    qq=q[r.index]; b=bil[r.index]; k=r.std()/qq.std(); s=b+k*(qq-b); z=stats(r); w=stats(s); d=r-qq; beta=np.cov(r-b,qq-b)[0,1]/np.var(qq-b); al=(r-b)-beta*(qq-b); print(f"{tag:34s} {z['cagr']:.1f}% Sharpe over bills {(r-b).mean()/r.std()*252**.5:.2f} fall {z['dd']:.0f}% | QQQ {stats(qq)['cagr']:.1f}% ({(qq-b).mean()/qq.std()*252**.5:.2f}) same swings {w['cagr']:.1f}% | diff t {t(d)[0]:.2f} | beta {beta:.2f} alpha {al.mean()*25200:.1f} t {t(al)[0]:.2f}")
R=pd.read_pickle(D/"thrown_R.pkl"); c=pd.read_csv(D/"thrown_rebuild.csv",index_col=0,parse_dates=True).ret; l=pd.read_csv(L.parent/"returns_thrown_out.csv",index_col=0,parse_dates=True).ret
line_(c,"my rolling"); line_(c[:"2025"],"my rolling to 2025"); line_(l,"lab's file"); line_(l[:"2025"],"lab's file to 2025"); m4=R[[(0,h) for h in (20,60,125,250)]].mean(axis=1); line_(m4["2016":],"mean of four holds"); line_(m4["2016":"2025"],"mean of four holds to 2025"); line_(m4["2012":"2025"],"mean of four, 2012-25"); m8=R.mean(axis=1); line_(m8["2016":],"mean of eight versions"); line_(m8["2016":"2025"],"mean of eight to 2025"); line_(R[(0,125)]["2016":"2025"],"fixed 125 to 2025")
print("lab by year"," ".join(f"{y}:{100*((1+g).prod()-1):.0f}" for y,g in l.groupby(l.index.year))); print("corr my rolling v lab daily %.2f"%c.corr(l),"| mean4 by year"," ".join(f"{y}:{100*((1+g).prod()-1):.0f}/{100*((1+q[g.index]).prod()-1):.0f}" for y,g in m4["2016":].groupby(m4["2016":].index.year)))
m4["2016":].rename("ret").rename_axis("date").to_csv(D.parent/"returns_thrown_out_no_choice.csv")
for cst in (.001,.0015):
    z=pd.concat([book(x,H,cost=cst)[0] for H in (20,60,125,250)],axis=1).mean(axis=1)["2016":]; print("cost",cst,"mean of four %.1f"%stats(z)["cagr"])
