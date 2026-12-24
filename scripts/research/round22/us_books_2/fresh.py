"""Filing Drift without stale news: skip a pick when the company's results release came n or more sessions before the buying session. January choice repeated, twins, thresholds chosen from the past."""
import sys
from us import *
import fd; from hedge import hedge, full
K=int(sys.argv[1]) if len(sys.argv)>1 else 0
L,_=fd.load(); B=fd.book(L); e=np.load(RR/"round21/filing_drift_2/data/ev_qo.npz"); nm=[str(x) for x in e["names"]]; n0=len(e["j"]); ag=np.full(len(L["j"]),np.nan); ag[:n0]=e["X"][:,nm.index("g_age")]
# autumn 2026 rows: from the 8-K table itself
k8=pd.read_parquet(RR/"round20/us_text/data/k8.parquet",columns=["j","k","items","am"]); k8=k8[k8["items"].str.contains("2.02",regex=False)&~k8.am.astype(bool)&(k8.k>0)].sort_values(["j","k"]); key=k8.j.values.astype("i8")*10000+k8.k.values
q=L["j"].astype("i8")*10000+L["a"].astype("i8")+1; a=np.searchsorted(key,q,"right")-1; a0=np.maximum(a,0); own=np.where((a>=0)&(k8.j.values[a0]==L["j"])&(q-key[a0]<=63),q-key[a0],np.nan)
m=np.isfinite(ag[:n0])&np.isfinite(own[:n0]); print("release age, mine v the feature (feature = 1 on the same evening):",pd.crosstab(np.clip(ag[:n0][m],0,6),np.clip(own[:n0][m],0,6)).values.tolist()[:4]); print("autumn rows",len(ag)-n0,"with a release",np.isfinite(own[n0:]).mean())
np.save(D/"rel_age.npy",own)
base=fd.grid(B,L); b=chain(base[0],pick(base[0])); hb=hedge(*full(*base))[0]; show("base",b); show("base hedged",hb); rows=[]; MS={0:base}; rng=np.random.default_rng(1); y=yr[np.maximum(L["i"],0)]
pool=np.flatnonzero(L["ok"]&(L["mc"]>=5e7)&(L["mc"]<2e9)&(L["g"]>.97)&(y>=2014))
for n in (1,2,3,4,6,11,16):
    old=np.nan_to_num(own,nan=-1)>=n; M,I=fd.grid(B,L,~old); MS[n]=(M,I); r=chain(M,pick(M)); h=hedge(*full(M,I))[0]; q=show(f"skip releases {n}+ sessions old",r); print("     ",dl(r,b)," flagged picks",old[pool].sum(),"of",len(pool)); show("     hedged",h); print("     ",dl(h,hb),"simple form",round(stats(M[SIMPLE])["cagr"],1),round(stats(M[SIMPLE])["sh"],2),flush=True); rows.append(["fresh",f"age>={n}",q["cagr"],q["sh"],""])
    if K and n in (2,6):
        z=[]
        for _ in range(K):
            u=np.zeros(len(old),bool)
            for yy in np.unique(y[pool]): p=pool[y[pool]==yy]; c=old[p].sum(); u[rng.choice(p[~old[p]],min(c,(~old[p]).sum()),replace=False)]=True
            M_,_=fd.grid(B,L,~u); z.append(stats(chain(M_,pick(M_)))["cagr"])
        print(f"     {K} random lists of the same size: mean {np.mean(z):.1f}, best {max(z):.1f}, beaten {100*np.mean(np.array(z)<q['cagr']):.0f}%",flush=True)
# rolling: each January the 54 x 6 versions compete together, best five by past Sharpe
ns=(0,2,3,4,6,11); M=np.vstack([MS[n][0] for n in ns]); I=np.vstack([MS[n][1] for n in ns])
for top in (5,15):
    C=pick(M,top=top); r,v=chain(M,C,I); show(f"rolling, freshness chosen too, best {top}",r); print("     ",dl(r,b),{Y:sorted({ns[c//54] for c in k}) for Y,k in C.items()})
    CC=pick(M,first=2015,top=top); r2,v2=chain(M,CC,I); h=hedge(r2,v2)[0]; show("     hedged",h); print("     ",dl(h,hb)); rows.append(["fresh rolling",f"top {top}",stats(r)["cagr"],stats(r)["sh"],""]); np.savez(D/f"fresh_roll{top}.npz",r=r,v=v,h=h)
trial(rows)
