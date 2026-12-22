"""Unlock jump short: point-in-time check of the schedule (first commit of the DefiLlama adapter), leave-one-out, controls."""
import json,glob,re
from base import *
L=Lab(); S=pd.read_parquet(HERE/"data/supply.parquet").asfreq("D").ffill(); Q=(L.age>180)&(L.qv.rank(axis=1,ascending=False)<=60); alt=L.net.where(Q).mean(axis=1).fillna(0)
E=pd.read_csv(HERE/"out/unlock_events.csv"); gid=dict(zip(E.key,E.gid)); slug={}
for p in glob.glob(str(ROOT/"data/cache/defillama_emissions/*.json")):
    d=json.load(open(p)); 
    if isinstance(d,dict): slug[d.get("gecko_id")]=[Path(p).stem,d.get("name") or "",d.get("pId") or ""]
nz=lambda s: re.sub(r"[^a-z0-9]","",str(s).lower())
A=pd.read_csv(HERE/"data/adapters.csv",header=None,names=["t","f"]); A["n"]=[nz(Path(x).stem) for x in A.f]; A=A.sort_values("t").drop_duplicates("n"); A=dict(zip(A.n,A.t))
XX={"arbitrum-foundation":"arbitrum","avalanche":"avax","binancesmartchain":"bsc","flowswap":"flow","immutablex":"immutable","injectiveorderbook":"injective","internetcomputer":"icp","stepn":"gmt","zetachain":"zeta"}
known={}
for k in S:
    g=gid.get(k); c=[nz(g)]+[nz(x) for x in slug.get(g,[])]+[nz(k.split(":")[1].removesuffix("USDT"))]
    c+=[XX[x] for x in c if x in XX]; hit=[A[x] for x in c if x in A]
    if not hit: hit=[t for n,t in A.items() for x in c[:2] if len(n)>=4 and len(x)>=4 and (x.startswith(n) or n.startswith(x))]
    if hit: known[k]=pd.Timestamp(min(hit),unit="s",tz="UTC")
print("covered",S.shape[1],"with adapter date",len(known),pd.Series(known).dt.year.value_counts().sort_index().to_dict())
kn=pd.DataFrame({k:L.o.index>=known[k] if k in known else np.zeros(len(L.o),bool) for k in L.o.columns},index=L.o.index)
def fac(N): return (S.shift(-N)/S-1).where(S>0).reindex(index=L.o.index,columns=L.o.columns)
def bk(f,thr,k=1.,mask=True,cap=.1,unit=.004,minage=30,hi=1e9,smooth=3,hd=None,U=None):
    U=(L.live&(L.qv>2e6)&(L.age>minage)) if U is None else U
    m=(f>thr)&(f<=hi)&U&mask; w=(unit/L.vol.clip(lower=.04)).where(m).clip(upper=cap).fillna(0); g=w.sum(axis=1); w=w.div(g.clip(lower=1),axis=0)
    W=-w.rolling(smooth,min_periods=1).mean().where(L.live,0); g=-W.sum(axis=1); return L.pnl(W,k)+g*(alt if hd is None else hd)-k*g.diff().abs().fillna(0)*15e-4,W,m
def p(t,x,W=None):
    s=stat(x,"2021-01-01"); print(f"{t:40s} cagr {s['cagr']:5.1f} sr {s['sr']:.2f} dd {s['dd']:4.1f}",years(x["2021":]),"" if W is None else "gross %.2f coins %d"%(-W["2021":].sum(axis=1).mean(),(W<0).any().sum()))
if __name__=="__main__":
    f=fac(30)
    x,W,m=bk(f,.2); p("all .2",x,W); p("2x cost",bk(f,.2,2)[0]); x,W,_=bk(f,.2,mask=kn); p("schedule public before (adapter date)",x,W)
    p("  2x",bk(f,.2,2,mask=kn)[0]); x,W,_=bk(f,.2,mask=~kn); p("not provably known",x,W)
    p("unhedged known",bk(f,.2,mask=kn,hd=0*alt)[0]); p("btc hedge known",bk(f,.2,mask=kn,hd=L.btc-L.btcf)[0])
    for a in (14,60,90,180): x,W,_=bk(f,.2,minage=a); p(f"age>{a}",x,W)
    x,W,m=bk(f,.2)
    c=(W*L.net).sum()+(-W).mul(alt,axis=0).sum(); print("coins",(c>0).sum(),(c<0).sum(),"top",c.nlargest(6).round(3).to_dict(),"worst",c.nsmallest(5).round(3).to_dict())
    y=x-((W*L.net)+(-W).mul(alt,axis=0))[c.nlargest(5).index].sum(axis=1); p("without best 5 coins",y)
    # placebo: same coins, factor shifted in time by random 60-400 days (30 draws)
    r=np.random.default_rng(1); z=[]
    for i in range(30):
        sh=int(r.integers(60,400))*(1 if r.random()<.5 else -1); z.append(stat(bk(f.shift(sh),.2)[0],"2021-01-01")["sr"])
    print("placebo shifted schedule SR mean %.2f max %.2f"%(np.nanmean(z),np.nanmax(z)))
    mm=(f>.2)&L.live&(L.qv>2e6)&(L.age>30); ex=(-(L.net)).add(alt,axis=0)
    print("bp/day all %.0f known %.0f unknown %.0f"%tuple(ex.where(q).stack().mean()*1e4 for q in (mm,mm&kn,mm&~kn)),"coin-days",int((mm&kn).sum().sum()),int((mm&~kn).sum().sum()))
