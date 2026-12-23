"""Only data to 2026-11-30: what a hedged pair earns a day after the coin has run, and after the perp has come loose above the spot."""
import eng as E, numpy as np, pandas as pd
V=("bn","by","hl"); A=E.pairs([(l,v) for l in ("spot","gs","bs") for v in V],sqmin=5e5); s=E.lay(A,E.simple(V,14)); n=E.IDX.get_indexer([pd.Timestamp("2026-11-30",tz="UTC")])[0]
lp=np.log(np.where(A["ratio"]>0,A["ratio"],1)).cumsum(0); run3=np.full(lp.shape,np.nan); run3[4:]=lp[3:-1]-lp[:-4]                         # return over the three days before today's open
g=np.nan_to_num(A["gain"],nan=0); live=A["live"].copy(); live[n:]=False; live[:365]=False
base=live&(np.nan_to_num(s,nan=-1)>3e-4)&(np.abs(np.nan_to_num(A["gap"],nan=1))<.03)
def row(n_,m):
    x=np.clip(g[m],-1,1); f=A["fund"][m]; print(f"{n_:34s} n {m.sum():6d} gain bps/day {x.mean()*1e4:7.1f} funding {np.mean(f)*1e4:6.1f} gap {np.mean(x-f)*1e4:7.1f} | std {x.std()*1e4:6.0f} | 0.1% {np.quantile(x,.001)*100:6.1f}% 1% {np.quantile(x,.01)*100:5.1f}% | worst {x.min()*100:6.1f}%")
print("paying pairs, by what the coin did in the last 3 days")
for a,b in ((-9,-.7),(-.7,-.3),(-.3,-.1),(-.1,.1),(.1,.3),(.3,.5),(.5,.8),(.8,1.2),(1.2,9)): row(f"3-day log return {a}..{b}",base&(run3>a)&(run3<=b))
print("any pair with both legs alive, by the gap of the perp over the spot at the last close, next day and next 3 days")
G=np.nan_to_num(A["gap"],nan=0); cs=np.vstack([np.zeros((1,g.shape[1])),np.cumsum(np.clip(g,-1,3),0)]); nx=np.full(g.shape,np.nan); nx[:-3]=cs[3:-1]-cs[:-4]
for a,b in ((-.9,-.1),(-.1,-.03),(-.03,-.01),(-.01,.01),(.01,.03),(.03,.06),(.06,.15),(.15,9)):
    m=live&(G>a)&(G<=b)&(np.nan_to_num(A["vol"])>=5e5); print(f"gap {a:+.0%}..{b:+.0%} n {m.sum():6d} next day {np.clip(g[m],-1,3).mean()*1e4:8.1f} bps median {np.median(g[m])*1e4:7.1f} | next 3 days {np.nanmean(nx[m])*1e4:8.1f} median {np.nanmedian(nx[m])*1e4:7.1f} | worst day {g[m].min()*100:.0f}%")
i,j=np.where(base&(g<-.05)); print("held-type days under -5%:",len(i),"of them with 3-day run above +50% log",int((run3[i,j]>.5).sum()),[(str(E.IDX[a].date()),A["name"][b],round(float(g[a,b])*100),round(float(run3[a,b]),2)) for a,b in zip(i,j)][-16:])
