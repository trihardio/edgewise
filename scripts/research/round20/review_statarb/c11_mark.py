"""Crash Net, 10 October 2025 21:15 UTC: the mark at bar lows in my version, in the lab weighting, and recomputed from the lab event file (gives its 34%)."""
import sys; sys.dont_write_bytecode=True
from c3_sim import *
P2=OUT.parents[2]/"round16/p2_data"; me=set(pd.read_csv(OUT/"memes.csv").iloc[:,0])
um=pd.read_parquet(OUT/"uni_memes.parquet"); d=um[um.day=="2025-10-10"]; print("top40 on the day: memes",d[(d.rk<=40)].sym.isin(me).sum())
A=load(); B=load("ev_0.001_0_memes.parquet"); B=B[~B.sym.isin(me)].copy(); B["n"]=1000
def mark(e,nm):
    r,t=sim(e,"5/10",1,40,1,0,trades=True); g={}
    lo0=int(pd.Timestamp("2025-10-10 20:30").timestamp()); t=t[(t.ts>=lo0-7200)&(t.ts<lo0+7200)]
    for z in t.itertuples():
        q=pd.read_parquet(P2/z.ex/"15m"/f"{z.sym}.parquet",columns=["low"]).low.loc["2025-10-10 20:30":"2025-10-10 22:00"]
        for T,v in q.items():
            if z.ts<=int(T.timestamp())<max(z.end,z.ts+900): a=g.setdefault(T,[0,0,set()]); a[0]+=z.w; a[1]+=z.w*(v/z.lim-1); a[2].add(z.sym)
    T=min(g,key=lambda k:g[k][1]); print(nm,T,"invested",round(g[T][0],2),"mark",round(g[T][1],3),"coins",len(g[T][2])); return g[T][2]
a=mark(A,"mine"); b=mark(B,"lab weights"); D=str(OUT.parents[1]/"statarb/data")+"/"
E=pd.read_parquet(D+"events15.parquet",columns=["i","t","sd","move","v","rk","meme"]); P=np.load(D+"paths15.npy",mmap_mode="r"); C=pd.read_csv(D+"coins.csv").symbol; t0=int((pd.Timestamp("2025-10-10 21:15")-pd.Timestamp("2019-12-01")).total_seconds()//900)
S=0; W=0; coins=set()
for m in (5,10):
    busy={}
    for x in E[(E.sd==1)&~E.meme&(E.rk<=40)&(E.t>=t0-5)&(E.t<=t0)&(E.move*E.v>=m*E.v+.001)].itertuples():
        if busy.get(x.i,0)>x.t: continue
        busy[x.i]=x.t+5; f=1-m*x.v; k=t0-x.t; p=(1-x.move*x.v) if k==0 else P[x.Index,k-1,2]
        tgt=f+.8*(1-f); hit=[z for z in range(max(k-1,0)) if P[x.Index,z,1]>=tgt*1.001]
        if k<=4 and not hit: S+=(p/f-1)/80; W+=1/80; coins.add(C[x.i])
print("lab events: invested",round(W,2),"mark",round(S,3),"coins",len(coins),"| in mine not in lab",sorted(b-coins)[:15],"| ranks in lab today of those", )
ra=E[(E.t>=t0-5)&(E.t<=t0)&(E.sd==1)].assign(s=lambda q:C[q.i].to_numpy()); print(ra[ra.s.isin(b-coins)].groupby("s")[["rk","meme","move"]].max().to_string())
