import sys; sys.dont_write_bytecode=True
from rebuild import *
from attack2 import book,line
import warnings; warnings.filterwarnings("ignore")
X=panel(); B=book(X); line("base",B)
# 1. everything worse at once, weights still learned on the normal-cost history
W=weights(X[[c for c in X if "band_all" not in c]],range(2020,2027))
def fixed(k):
    Z=panel(**k); Y=Z[Z.index.year>=2020][W.columns]; return Y*W.loc[Y.index.year].set_index(Y.index)
line("2x cost",fixed(dict(cost=2))); line("2x cost+5min late+night 16:01",fixed(dict(cost=2,delay=1,late_night=True)))
# 2. luck 2023-26: skip rule against random skips; night size against shuffled sizes
rg=np.random.default_rng(1)
for m in ("NQ","ES"):
    o,_=pieces(m); o=o[o.index.year>=2023]; sr=lambda a:a.mean()/a.std()*252**.5
    size=np.where(o.z>-1,1.,np.where(o.z>-1.5,.5,0.)); s0=sr(o.band_all*size); t=[sr(o.band_all.to_numpy()*rg.permutation(size)) for _ in range(2000)]
    bad=o.band_all[o.z<-1]; print(m,"skip rule",round(s0,2),"random >=",np.mean(np.array(t)>=s0),"| days z<-1:",len(bad),"mean bp",round(bad.mean()*1e4,1),"by year",{int(y):round(g.mean()*1e4) for y,g in bad.groupby(bad.index.year)})
    g=o.night_all_gross.to_numpy(); v=o.ns.to_numpy(); c=2*COST[m]/20000 if m=="NQ" else 2*COST[m]/5500
    s1=sr(pd.Series(g*v-v*c)); t=[sr(pd.Series(g*(p:=rg.permutation(v))-p*c)) for _ in range(2000)]; print(m,"night",round(s1,2),"shuffled >=",np.mean(np.array(t)>=s1),"always long",round(sr(pd.Series(g-c)),2),"without 5 best nights",round(sr(pd.Series(np.where(g*v>=np.sort(g*v)[-5],0,g*v-v*c))),2))
# 3. whole contracts: $100,000 from each start year, compounding, MNQ $2 and MES $5
MULT={"NQ":2.,"ES":5.}; pp={m:pieces(m)[1] for m in MULT}; gg={m:np.load(HERE/f"data/{m}.npz",allow_pickle=True) for m in MULT}
def whole(E0,start,rnd=np.round):
    out={}; eq=E0; days={m:pd.to_datetime(gg[m]["days"][gg[m]["full"]]) for m in MULT}; D=days["NQ"]; ix=[i for i in range(len(D)) if D[i].year>=start]
    px={m:np.hstack([gg[m]["o"][gg[m]["full"]],gg[m]["c"][gg[m]["full"]][:,-1:]]) for m in MULT}; nt=0
    for i in ix:
        pnl=0.; w=W.loc[D[i].year]
        for m in MULT:
            p=pp[m]; mu=MULT[m]; op=px[m][i,0]; u=eq/(op*mu); c=COST[m]*mu
            t=rnd(u*(w["band_"+m]*p["band"][i,:78]+w["fade_"+m]*p["fade"][i,:78])); pnl+=(t*np.diff(px[m][i])).sum()*mu-np.abs(np.diff(np.r_[0,t,0])).sum()*c
            k=rnd(u*w["orb_"+m]); f=X[f"orb_{m}"][D[i]]; pnl+=k*f*op*mu
            n=rnd(u*w["night_"+m]*p["night"][i]); f=X[f"night_{m}"][D[i]]/p["night"][i] if p["night"][i]>0 else 0; pnl+=n*f*op*mu
        out[D[i]]=pnl/eq; eq*=1+pnl/eq
    return pd.Series(out)
for y in (2020,2023,2024,2025,2026):
    r=whole(1e5,y); s=stats(r); f=stats(whole(1e5,y,lambda a:a)); print("whole contracts from",y,s["cagr"],s["sharpe"],s["dd"],"| fractions",f["cagr"],f["sharpe"],s["years"])
    if y==2020: r.to_frame("ret").rename_axis("date").to_csv(HERE/"returns_nasdaq_day_book.csv")
for E in (25e3,50e3): r=whole(E,2023); s=stats(r); print("start",E,"from 2023",s["cagr"],s["sharpe"],s["dd"])
# 4. the lab's CSV: green shares
lab=pd.read_csv(HERE.parent/"nq_day/returns_nasdaq_day_book.csv",index_col=0,parse_dates=True).ret
for n,r in (("lab",lab),("mine",whole(1e5,2020))):
    a=r[r!=0]; print(n,"green days %.1f"%((a>0).mean()*100),*["%s %.1f"%(k,((1+r).resample(f).prod().sub(1)>0).mean()*100) for k,f in (("weeks","W-FRI"),("months","ME"),("quarters","QE"))],"avg up %.2f dn %.2f worst %.2f"%(a[a>0].mean()*100,a[a<0].mean()*100,a.min()*100),"ex-2020",stats(r["2021":])["cagr"],stats(r["2021":])["sharpe"],"fresh %.1f"%(((1+r["2026-12-14":]).prod()-1)*100), "n",len(a))
