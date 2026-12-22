"""Unlock jump short: walk-forward chain, sizes, stresses. Writes returns_unlock_short.csv (schedule provably public before the trade) and returns_unlock_short_all.csv."""
from infl2 import *; from hedges import series; from unl_wf import wf
H=series()
def chain(pk,mk,unit=.004,cap=.1,k=1.,hd=None,lag=0,minq=2e6):
    out=[];WW=[]
    for Y,(N,thr,ma,h) in pk:
        U=L.live&(L.qv>minq)&(L.age>ma); f=fac(N).shift(lag); r,W,m=bk(f,thr,k,mask=mk,unit=unit,cap=cap,minage=ma,U=U,hd=H[h if hd is None else hd].reindex(L.o.index).fillna(0) if hd!="none" else 0*alt); out.append(r[str(Y)]); WW.append(W.loc[str(Y)])
    return pd.concat(out),pd.concat(WW)
def q(n,x,W=None): s=stat(x); print(f"{n:30s} cagr {s['cagr']:.1f} sr {s['sr']:.2f} dd {s['dd']:.1f}",years(x),"" if W is None else "gross %.2f max %.2f coins %d"%(-W.sum(axis=1).mean(),-W.sum(axis=1).min(),(W<0).any().sum()))
if __name__=="__main__":
    for nm,mk,fl in (("known",kn,"known"),("all",True,"all")):
        R1=pd.read_pickle(HERE/f"out/unl_wf_{fl}.pkl"); x,pk=wf(R1); print(nm,pk)
        for u,c in ((.004,.1),(.008,.2),(.012,.3),(.02,.5)): r,W=chain(pk,mk,u,c); q(f" size x{u/.004:.0f}",r,W)
        r,W=chain(pk,mk,.008,.2); r["2022-01-01":].rename("ret").rename_axis("date").round(8).to_csv(HERE/("returns_unlock_short.csv" if fl=="known" else "returns_unlock_short_all.csv"))
        q(" x2, 2x costs",chain(pk,mk,.008,.2,2.)[0]); q(" x2, 5x costs",chain(pk,mk,.008,.2,5.)[0]); q(" x2, no hedge",chain(pk,mk,.008,.2,hd="none")[0]); q(" x2, one day late",chain(pk,mk,.008,.2,lag=1)[0]); q(" x2, 3 days late",chain(pk,mk,.008,.2,lag=3)[0]); q(" x2, qv>10m",*chain(pk,mk,.008,.2,minq=1e7))
        y=r.groupby(r.index.year).sum(); q(f" x2, without {y.idxmax()}",r[r.index.year!=y.idxmax()])
        c=(W*L.net.reindex(W.index)).sum()+(-W).mul(alt.reindex(W.index),axis=0).sum(); c=c[W.lt(0).any()]; print("  coins won",(c>0).sum(),"lost",(c<0).sum(),"best",c.nlargest(4).round(3).to_dict(),"worst",c.nsmallest(4).round(3).to_dict())
        rng=np.random.default_rng(3); z=[]
        for i in range(40):
            sh=int(rng.integers(60,400))*(1 if rng.random()<.5 else -1); out=[]
            for Y,(N,thr,ma,h) in pk: out.append(bk(fac(N).shift(sh),thr,mask=mk,unit=.008,cap=.2,minage=ma,hd=H[h].reindex(L.o.index).fillna(0))[0][str(Y)])
            s=stat(pd.concat(out)); z.append((s["sr"],s["cagr"]))
        z=np.array(z); print("  shifted schedules (40): SR mean %.2f, 95th pct %.2f, max %.2f; cagr mean %.1f max %.1f"%(np.nanmean(z[:,0]),np.nanpercentile(z[:,0],95),np.nanmax(z[:,0]),z[:,1].mean(),z[:,1].max()))
