"""Report Week: strong fresh quarterly reports of bigger companies, bought 15 minutes after an evening acceptance when it trades (minute bars) or else at the next opening (10 bps worse than the table), kept H sessions, with an index short of the same size against it. Rolling January choice, twins, costs, luck."""
from us import *
import itertools, fd; from hedge import hedge, weights
import reportday2 as Q
L,_=fd.load(); own=np.nan_to_num(np.load(D/"rel_age.npy"),nan=-1); I=np.maximum(L["i"],0); j=L["j"].astype(int); hs=L["hs"].astype("f8"); mc=L["mc"]; SC={"g":L["g"],"z":Q.z,"s":Q.s}; e=pd.read_parquet(D/"rd_eve.parquet").drop_duplicates("a"); e=e[e["last"].notna()&e.b15.notna()&e.c.notna()]
eo=L["eo"].astype("f8").copy(); r1=1/eo-1; eo[(r1<-.8)|(r1>2)]=np.nan; eo*=1.001; ev=np.zeros(len(eo),bool); ev[e.a.values]=True; eo[e.a.values]=(e.b15/e.c).values*(1+2*e.hs.values); base=L["ok"]&(own<3)&np.isfinite(eo)&(mc>=5e8)&(hs<.005)&(yr[I]>=2014); W={k:weights(x)[6:7] for k,x in (("SPY",SPY),("IWM",IWM))}; REF={"SPY":SPY,"IWM":IWM}
S={"500m+":5e8,"2bn+":2e9}; V=list(itertools.product(("g","z","s"),(.9,.95,.98),(1,3,5,10,21),(10,20),S)); K={}
bk={}
for c in (1.,2.): bk[c]=Book(j[base],I[base],eo[base],hs[base]*c+.0005*c,L["g"][base])
ix=np.flatnonzero(base); print("reports",len(ix),"evening fills",ev[ix].sum(),"by size",{k:int((mc[ix]>=v).sum()) for k,v in S.items()})
def run(v,c=1.,SC=SC,log=False): s,cut,H,n,z=v; x=np.nan_to_num(SC[s][ix],nan=-1).astype("f8"); return bk[c].run(np.flatnonzero((x>cut)&(mc[ix]>=S[z])),H,n,score=x,log=log)
hd=lambda r,v,ref="SPY",fee=.003: hedge(r,v,fee=fee,trade=.0002,credit=1.,idx=REF[ref],only=0,W=W[ref])[0]
if __name__=="__main__":
    ye=yr>=2016; M,Iv=map(np.array,zip(*[run(v) for v in V])); M2=np.array([run(v,2.)[0] for v in V]); HD=np.array([hd(a,b) for a,b in zip(M,Iv)]); HD2=np.array([hd(a,b) for a,b in zip(M2,Iv)]); rows=[]; xs=(HD[:,ye]-TB[ye]).mean(1)/HD[:,ye].std(1)*252**.5; print("versions",len(V),"hedged excess Sharpe: median",np.median(xs).round(2),"best",xs.max().round(2),"above 0",(xs>0).mean().round(2))
    for d,nm in ((2,"held"),(4,"size"),(0,"score"),(1,"cut")): print(nm,{str(u):np.median(xs[[v[d]==u for v in V]]).round(2) for u in dict.fromkeys(v[d] for v in V)})
    for z in ("all","2bn+"):
        k=np.array([q for q,v in enumerate(V) if z=="all" or v[4]==z]); show(f"{z}: hedged, mean of {len(k)}",HD[k].mean(0)); show("     2x costs",HD2[k].mean(0))
        for top in (5,20):
            C=pick(HD[k]-TB,top=top); r,w=chain(HD[k],C,Iv[k]); s=show(f"     best {top} each January, hedged",r); s2=show("       2x costs",chain(HD2[k],C)); s3=show("       not hedged",chain(M[k],C)); print("       used",w[ye].mean().round(3),"green",np.round(s["green"],1),[V[k[a]] for a in C[2026][:3]],"beta to SPY",np.polyfit(SPY[ye],r[ye],1)[0].round(2),flush=True); rows.append(["report week",f"{z} best {top} hedged",s["cagr"],s["sh"],f"2x costs {s2['cagr']:.1f}"]); np.savez(D/f"rw_{z}_{top}.npz",r=r,w=w,r2=chain(HD2[k],C),plain=chain(M[k],C))
    trial(rows); rng=np.random.default_rng(6)
    for v in (("z",.95,5,20,"500m+"),("z",.95,5,20,"2bn+"),("z",.95,21,20,"2bn+"),("g",.95,10,20,"500m+")):
        r,w,tr=run(v,log=True); h=hd(r,w); s=show(f"simple {v} hedged",h); m=np.isfinite(tr)&(yr[I[ix]]>=2016); q=tr[m]; print(f"     trades {len(q)} on {len(np.unique(I[ix][m]))} days, win {100*(q>0).mean():.0f}% mean {100*q.mean():+.2f} median {100*np.median(q):+.2f} right {100*q[q>0].mean():+.1f} wrong {100*q[q<0].mean():+.1f} (not hedged)"); sh=[]
        for _ in range(100): f=np.isfinite(SC[v[0]]); p=np.full(len(f),np.nan); p[f]=rng.permutation(SC[v[0]][f]); a,b=run(v,SC={v[0]:p}); sh.append(stats(hd(a,b))["cagr"])
        print(f"     100 shuffled scores: mean {np.mean(sh):.1f} best {np.max(sh):.1f} real {s['cagr']:.1f}",flush=True)
