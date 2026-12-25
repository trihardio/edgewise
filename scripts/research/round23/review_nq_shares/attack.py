"""Attacks on both claims: late fills, dearer fills, luck, few days, bills, opening print."""
from gap import *
g=np.random.default_rng(23); sh=lambda a:a.mean()/a.std()*252**.5
def late(n): return np.c_[GQ["o"][:,n:],np.repeat(GQ["off"][:,None],n,1)]
print("1. DAY HALF, late and dear fills, $13,500")
show("5 minutes late",day(off=late(1))); show("15 minutes late",day(off=late(3))); show("2 cents a share",day(slip=.02)); show("3 cents a share",day(slip=.03))
o1=np.load(H/"data/QQQ.npz")["o1"]; o1=np.where(np.isnan(o1),late(1),o1); a,b=day(),day(off=o1); y=a.index.year>=2025; print("1 minute late 2025-26 (one-minute bars exist)",stat(b[y]),"on time",stat(a[y]))
r,pos,turn=day(ret=True); x=r[r!=0]; lab=pd.read_csv(H/"data/day_lab_reading.csv",index_col=0,parse_dates=True).ret
print("traded",len(x),"green",round((x>0).mean()*100,1),"t",round(r.mean()/r.std()*len(r)**.5,2),"t 23-26",round(r[r.index.year>2022].mean()/r[r.index.year>2022].std()*(r.index.year>2022).sum()**.5,2),"last 250",stat(r[-250:]),"without 2022",stat(r[r.index.year!=2022]),"without best 10/20 days",stat(r.drop(r.nlargest(10).index)),stat(r.drop(r.nlargest(20).index)),"turn/day",round(np.mean(turn),2),"worst",round(r.min()*100,2),r.idxmin().date())
bh=(GQ["off"][1:]+GQ["div"][1:])/GQ["off"][:-1]-1; bh=pd.Series(bh,GQ["d"][1:]).reindex(r.index); print("beta",round(np.polyfit(bh,r,1)[0],3),"corr",round(bh.corr(r),2),"QQQ held",stat(bh),"mean position when in",round(np.abs(pos).max(1)[np.abs(pos).max(1)>0].mean(),2),"long share",round((pos>0).sum()/(pos!=0).sum(),2))
m=GQ["d"].year>=2020; mv=(np.diff(np.c_[GQ["o"],GQ["off"]],axis=1)/GQ["op"][:,None])[m]; yr=GQ["d"][m].year
for n,k in (("20-26",yr>0),("23-26",yr>2022),("24-26",yr>2023)):
    p,q=pos[k],mv[k]; t=sh((p*q).sum(1)); tw=np.array([sh((p[g.permutation(len(p))]*q).sum(1)) for _ in range(2000)]); print("   luck, positions of another day",n,"gross Sharpe",round(t,2),"best twin",round(tw.max(),2),"as good",(tw>=t).sum(),"of 2000")
bs=np.array([np.mean(np.concatenate([r.to_numpy()[i:i+21] for i in g.integers(0,len(r)-21,84)]))*25200 for _ in range(4000)]); print("   mean a year, 5/50/95%",np.percentile(bs,[5,50,95]).round(1))
print("2. WHOLE BOOK, $25,000")
R=run(25000,Q=GQ,S=GS); N=run(25000,day=False,Q=GQ,S=GS); w=R.ret; ns=N.turn/2
bill=pd.Series({2020:.4,2021:.05,2022:2.0,2023:5.1,2024:5.0,2025:4.2,2026:3.6}).reindex(w.index.year).to_numpy()/25200
NW=np.r_[0,[0]*0]; W=BASE[1]; _,_,vq,sq,_,_=PQ; ss=PS[3]; ws=np.array([W[y]["nQ"]*a+.8*W[y]["nS"]*b if y>=2020 else 0 for y,a,b in zip(GQ["d"].year,sq,ss)]); ws=np.where((ws>=.25)&~GQ["half"],ws,0); held=pd.Series(np.r_[0,ws[:-1]],GQ["d"])[m]
show("whole book",w); show("less bill interest on the money in shares at night",w-held.to_numpy()*bill); print("mean night size",round(held.mean(),2),"nights",(held>0).mean().round(2)); show("bills",pd.Series(bill,w.index))
def night(op,sz=None):   # fractional, half a cent a side
    z=pd.Series(np.r_[0,(op[1:]+.85*GQ["div"][1:])/GQ["off"][:-1]-1],GQ["d"])[m]; s=held if sz is None else sz; return z*s-s*.012/GQ["op"][m]
show("night, sold at first 09:30 print",night(GQ["op"])); show("night, sold at 09:35",night(GQ["o"][:,1])); o31=np.load(H/"data/QQQ.npz")["o1"][:,0]; o31=np.where(np.isnan(o31),GQ["o"][:,1],o31); show("night, sold at 09:31 (09:35 before 2025)",night(o31)); show("night, sold at Yahoo's open",night(GQ["yo"]))
al=pd.Series(np.where(np.r_[False,~GQ["half"][:-1]],held.mean(),0),GQ["d"])[m]; show("long every night at the same mean size",night(GQ["op"],al))
z=night(GQ["op"],pd.Series(1.,GQ["d"])[m]); 
for n,k in (("20-26",yr>0),("23-26",yr>2022)):
    s,q=held[k].to_numpy(),z[k].to_numpy(); t=sh(s*q); tw=np.array([sh(g.permutation(s)*q) for _ in range(2000)]); print("   luck, random nights",n,"Sharpe",round(t,2),"median",round(np.median(tw),2),"as good",(tw>=t).sum(),"of 2000; mean after high votes bp",round(q[s>.4].mean()*1e4,1),"other",round(q[s<=.4].mean()*1e4,1))
for e in (2500,5000,10000,13500,25000,100000): A,B=run(e,Q=GQ,S=GS).ret,run(e,night=False,Q=GQ,S=GS).ret; print("size",e,"whole",stat(A),"day",stat(B))
show("whole book decided 15:45, votes to 16:00",run(25000,late_night=True,Q=GQ,S=GS).ret)
print("3. OLD FORM: micro contracts, round 22's reviewer, same days")
for f in ("returns_nasdaq_day_book","returns_nasdaq_day_book_1min_late"):
    c=pd.read_csv(H.parents[1]/f"round22/review_nq_day/{f}.csv",index_col=0,parse_dates=True).ret; big=run(100000,Q=GQ,S=GS).ret; j=pd.concat([c,big,w],axis=1,keys=["old","new100k","new25k"]).dropna(); show(f+" $100k",j.old); show("  shares $100k same days",j.new100k); d=j.new100k-j.old; print("   corr",round(j.corr().iloc[0,1],2),"difference a year",round(d.mean()*25200,1),"t",round(d.mean()/d.std()*len(d)**.5,2))
