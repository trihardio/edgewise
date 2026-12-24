"""Bigger positions where the evidence is stronger, on the fresh-only Filing Drift: trouble (late notice or going-concern report within 126 sessions), both independent models over the cut, insiders buying. Twins: the same share of picks a year, drawn at random."""
from us import *
import fd; from hedge import hedge, full
E=pd.read_parquet(RR/"round21/vetoes/data/us_flags.parquet"); g=pd.read_parquet(RR/"round21/filing_drift_2/data/do_not_buy_going_concern.parquet"); E=pd.concat([E,pd.DataFrame({"kind":"going concern","j":g.j.astype("int32"),"k":np.searchsorted(days,g.known_evening.values.astype("datetime64[D]"),"right").astype("int32")})])
L,_=fd.load(); B=fd.book(L); own=np.load(D/"rel_age.npy"); fr=~(np.nan_to_num(own,nan=-1)>=3); g2,bl=np.load(D/"g2.npy"),np.load(D/"blend.npy"); j,i=L["j"].astype(int),np.maximum(L["i"],0); y=yr[i]; q=j.astype("i8")*10000+i
def flag(kinds,w): x=E[E.kind.isin(kinds)]; key=np.sort(x.j.values.astype("i8")*10000+x.k.values); a=np.maximum(np.searchsorted(key,q,"right")-1,0); return (key[a]//10000==j)&(q-key[a]<=w)&(q>=key[a])
TROUBLE=flag(["nt","nt weak","nt doubt","going concern"],126); e=np.load(RR/"round21/filing_drift_2/data/ev_qo.npz"); nm=[str(x) for x in e["names"]]; INS=np.zeros(len(j),bool); INS[:len(e["j"])]=np.nan_to_num(e["X"][:,nm.index("i_n")])>=2; BOTH=(L["g"]>.97)&(np.nan_to_num(g2)>.97)
if __name__=="__main__":
    F=B.fwd(21); p=L["ok"]&fr&(L["mc"]>=5e7)&(L["mc"]<2e9)&(L["g"]>.97)&(y>=2014)&np.isfinite(F); tt=lambda m:f"{(p&m).sum()} earn {100*F[p&m].mean():+.1f} v {100*F[p&~m].mean():+.1f} t {(F[p&m].mean()-F[p&~m].mean())/np.sqrt(F[p&m].var()/(p&m).sum()+F[p&~m].var()/(p&~m).sum()):+.1f}"
    for n,m in (("trouble",TROUBLE),("both models",BOTH),("two insiders buying",INS),("half-spread under 0.5%",L["hs"]<.005),("price under $5",L["px"]<5)): print("fresh picks,",n,tt(m),"| years better",sum(F[p&m&(y==u)].mean()>F[p&~m&(y==u)].mean() for u in range(2014,2027)),"of 13")
    M,I=fd.grid(B,L,fr); r0=chain(M,pick(M)); h0=hedge(*full(M,I))[0]; show("fresh, equal sizes",r0); show("     hedged",h0); rng=np.random.default_rng(2); rows=[]; pool=np.flatnonzero(p|(L["ok"]&fr&(L["mc"]>=5e7)&(L["mc"]<2e9)&(L["g"]>.97)))
    for n,m in (("trouble",TROUBLE),("both models",BOTH),("trouble or both",TROUBLE|BOTH),("insiders",INS)):
        for a,b in ((1.5,1.),(2.,1.),(1.5,.75),(2.,.5)):
            w=np.where(m,a,b).astype("f8"); M1,I1=fd.grid(B,L,fr,w=w); r=chain(M1,pick(M1)); h=hedge(*full(M1,I1))[0]; s=show(f"{n} x{a}, others x{b}",r); z=[]
            if (a,b)==(1.5,1.):
                for _ in range(60):
                    u=np.zeros(len(j),bool)
                    for v in np.unique(y[pool]): pp=pool[y[pool]==v]; u[rng.choice(pp,m[pp].sum(),replace=False)]=True
                    M2,_=fd.grid(B,L,fr,w=np.where(u,a,b).astype("f8")); z.append(stats(chain(M2,pick(M2)))["cagr"])
            print("     ",dl(r,r0),f"| hedged {stats(h)['cagr']:.1f} Sh {stats(h)['sh']:.2f}",dl(h,h0),f"| twins mean {np.mean(z):.1f} beaten {100*np.mean(np.array(z)<s['cagr']):.0f}%" if z else "",flush=True); rows.append(["tilt",f"{n} {a}/{b}",s["cagr"],s["sh"],""])
    trial(rows)
