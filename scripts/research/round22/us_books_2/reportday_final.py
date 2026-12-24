"""Report Day, final numbers: fills at the opening auction, 09:31 or 09:35 (own minute price where there is one, else the mean loss found by rd_open.py), choice each January on returns over bills, twins, costs, luck, trades. Writes the returns files."""
from us import *
import reportday2 as Q
from reportday2 import *
t=pd.read_parquet(D/"rd_open.parquet"); ye=yr>=2016; rows=[]
def late(c):
    """what an entry at c loses against the opening, by event, long and short apart (mean elsewhere)"""
    o={}
    for sg,m in ((1,t[["g","s","z"]].max(1)>.95),(-1,t[["g","s","z"]].min(1)<.05)): q=t[m]; d=(sg*(q["first"]-q[c])).clip(-.3,.3).dropna(); f=np.full(len(g),d.mean()); f[q.a.loc[d.index].values]=d.values; o[sg]=f
    return o
def book(v,score,c=1.,fr=None):
    z_,h,lc,sc,n,s_,f=v; a,b=SZ[z_]; m=ok&(L["mc"]>=a)&(L["mc"]<b)&(hs<h)&(own<3); r=np.zeros(T); w=np.zeros(T); tr=[]
    for sg,on in ((1,s_!="short"),(-1,s_!="long")):
        if on: x,u,o=day(m&((score>lc) if sg>0 else (score<sc)),sg,n,score,c,None if fr is None else fr[sg]); r+=x; w+=u; tr.append((sg,o))
    return r+TB,w,tr
def mats(c=1.,fr=None): o=[book(v,np.where(np.isfinite(x),x,.5),c,fr)[:2] for x in SC.values() for v in V2]; return np.array([a for a,_ in o],"f4"),np.array([b for _,b in o],"f4")
FR={"opening":None,"09:31":late("k31"),"09:35":late("k35")}; print("mean loss, long and short, bps:",{k:[round(1e4*v[sg].mean()) for sg in (1,-1)] for k,v in FR.items() if v}); keep={}
for nm,fr in FR.items():
    M,W=mats(1.,fr); M2,_=mats(2.,fr); X=(M-TB).astype("f8")
    for sd in ("long","both"):
        k=np.array([q for q,v in enumerate(ALL) if v[6]==sd]); a=M[k].mean(0); q=show(f"{nm} {sd}: all {len(k)} versions, equal parts",a); show("     2x costs",M2[k].mean(0)); keep[f"{nm} {sd} all"]=a
        for top in (5,50): C=pick(X[k],top=top); r,w=chain(M[k],C,W[k]); q=show(f"     best {top} each January",r); r2=chain(M2[k],C); show("     2x costs",r2); keep[f"{nm} {sd} {top}"]=r; print("     used",w[ye].mean().round(3),"days with a trade",(w[ye]>0).mean().round(2),"most on one day",w[ye].max().round(2),"2026:",[ALL[k[x]][:6] for x in C[2026][:2]],flush=True); rows.append(["report day final",f"{nm} {sd} best {top}",q["cagr"],q["sh"],f"2x costs {stats(r2)['cagr']:.1f}"])
np.savez(D/"reportday_final.npz",**keep); trial(rows)
S=("300+",.005,.95,.05,10,"both","fresh")
for nm,fr in FR.items():
    for sn in ("g","z"):
        for sd in ("long","both"):
            v=S[:5]+(sd,"fresh"); x=np.where(np.isfinite(SC[sn]),SC[sn],.5); r,w,tr=book(v,x,1.,fr); q=show(f"simple form {nm} score {sn} {sd}",r); show("     2x costs",book(v,x,2.,fr)[0])
            e=np.concatenate([sg*r1[o]-2*(hs[o]+.0005)-(0 if fr is None else fr[sg][o]) for sg,o in tr]); d=np.concatenate([I[o] for _,o in tr]); m=yr[d]>=2016; e,d=e[m],d[m]; tq=r[ye&(w>0)]; print(f"     trades {len(e)} on {len(np.unique(d))} days, win {100*(e>0).mean():.0f}%, mean {100*e.mean():+.2f}, median {100*np.median(e):+.2f}, when right {100*e[e>0].mean():+.1f}, when wrong {100*e[e<0].mean():+.1f}; trading days green {100*(tq>0).mean():.0f}%, used {w[ye].mean():.3f}, most {w[ye].max():.1f}, worst day {q['green'][3]:.1f}",flush=True)
rng=np.random.default_rng(3); v=S; x=np.where(np.isfinite(z),z,.5); r,w,tr=book(v,x); zz=[]
for _ in range(200): zz.append(stats(book(v,np.where((x>.95)|(x<.05)|True,rng.permutation(x),x))[0])["cagr"])
print("200 shuffled scores (same reports, costs, sizes): mean",np.mean(zz).round(1),"best",np.max(zz).round(1),"real",stats(r)["cagr"].round(1))
