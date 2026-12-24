"""Where the Notice Night money comes from: nights when the pick really was named that evening against the rest; book statistics with bills; flags without hand removals; 5.47% check."""
from own import *
import notice as nt
ch=pd.read_csv(D/"changes.csv",parse_dates=["date"]); EFF={}
for r in ch[ch["add"].notna()].itertuples(): EFF.setdefault(MAP.get(r[2],r[2]),[]).append(r.date)
def named(t,nx):
    n=pd.Timestamp(nx); return any(pd.Timedelta(days=2)<=e-n<=pd.Timedelta(days=9) for e in EFF.get(MAP.get(t,t),[]))
def split(q,tag):
    z=np.array([named(t,n) for t,n in zip(q.t,q.next)]); 
    for nme,w in (("named that evening",z),("not named",~z)): x=q.x[w]; print(f"  {tag:22s} {nme:20s} {len(x)} nights {100*x.mean():+.2f}% t{x.mean()/x.std()*len(x)**.5:.1f} median {100*x.median():+.2f} sum {100*x.sum():+.1f}")
    print("     named:"," ".join(f"{r.next[2:7]}:{r.t}{100*r.x:+.1f}" for r in q[z].itertuples())); print("     biggest not named:"," ".join(f"{r.next[2:]}:{r.t}{100*r.x:+.1f}" for r in q[~z].sort_values("x").iloc[[0,1,2,-5,-4,-3,-2,-1]].itertuples()))
irx=pd.read_parquet(D/"px"/"^IRX.parquet").close.reindex(CAL).ffill()/100; bil=bars("BIL").c.reindex(CAL).pct_change().fillna(0)["2015":]
def book(c,tag):
    r=bil.copy(); r.loc[pd.to_datetime(c.index)]+=c.values; e=r-bil; v=(1+r).cumprod(); n=len(r)/252; cg=100*(v.iloc[-1]**(1/n)-1); q=bars("QQQ").c.reindex(CAL).pct_change()["2015":]; k=r.std()/q.std(); s=bil+k*(q-bil)
    print(f"  BOOK {tag}: {cg:.2f}% a year (bills {100*((1+bil).prod()**(1/n)-1):.2f}), Sharpe over bills {e.mean()/e.std()*252**.5:.2f}, fall {100*(1-v/v.cummax()).max():.1f}% | QQQ+bills same swings {100*((1+s).prod()**(1/n)-1):.2f}% | corr QQQ {r.corr(q):.2f}"); return r
if __name__=="__main__":
    lp=labpicks(); A=["PDD","ARM","AZN"]; na=rerank(lp,A)
    split(ref(lp,"lab"),"lab line"); split(ref(na,"lab no ADS"),"lab no ADS"); p=mypicks(0,0); split(ref(p,"mine"),"mine")
    c0,_,_=chain(lp,decs(),"lab"); c1,_,_=chain(na,decs(A),"no ADS"); c2,_,_=chain(p,decs(A),"mine"); c3,_,_=chain(mypicks(1,0),decs(A),"mine, listed classes")
    book(c0,"lab"); r1=book(c1,"no ADS"); book(c2,"mine"); book(c3,"mine listed"); r1.rename("ret").rename_axis("date").to_csv(D.parent/"returns_notice_night_corrected.csv"); print("  by year over bills, no ADS",(100*c1.groupby(c1.index.str[:4]).apply(lambda x:(1+x).prod()-1)).round(1).to_dict())
    lw=pd.read_parquet(L/"low.parquet"); nt.FLAG["10bp"]=set(lw.d.str[:7]); nt.FLAG["9bp"]=set(lw.d[lw.w2<9].str[:7]); print("flags without the hand removals: months",len(nt.FLAG["10bp"]),len(nt.FLAG["9bp"])); chain(lp,decs(),"lab line, raw flags"); chain(na,decs(A),"no ADS, raw flags")
