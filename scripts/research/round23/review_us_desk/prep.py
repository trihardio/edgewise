"""My event list for the three sleeves, with return paths of the companies used. Written before opening the lab's code. -> data/pre.npz, data/evt.parquet"""
import numpy as np,pandas as pd,duckdb,warnings; from pathlib import Path
warnings.simplefilter("ignore"); H=Path(__file__).resolve().parent; R=H.parents[1]; W=R/"round22/review_us_dead/data"; F=R/"round19/us_factory/data"
z=np.load(F/"meta.npz"); days,SRC,END,LAST,ciks=(z[k] for k in("days","SRC","END","LAST","ciks")); T=len(days); N=len(ciks)
e=pd.read_parquet(W/"E_new.parquet"); et=pd.to_datetime(pd.read_parquet(W/"times.parquet").et).values[e.row.values]; e["et"]=et; sc=np.load(H/"data/sc.npz"); e["g"],e["s"],e["z"]=sc["g"],sc["s"],sc["z"]; e["live"]=False
# rows of the paper book since the table ends (its own live scores)
A=np.load(R/"round21/review_filing_drift_2/data/attack.npz"); NL=len(np.load(R/"round21/filing_drift_2/data/sc_qo_full3.npz")["grand"]); L={k[2:]:A[k][NL:] for k in A.files if k.startswith("L_")}
u=pd.DataFrame(dict(j=L["j"].astype(int),a=L["a"].astype(int),a0=L["a0"].astype(int),mc=L["mc"],px=L["px"],hsc=L["hs"],hs=L["hs"],g=A["G"][NL:],opn=L["opn"].astype(bool),g0=L["g0"])); P=np.load(F/"P.npy",mmap_mode="r"); DV=np.load(F/"DV.npy",mmap_mode="r")
s=u.a.values+1; i=np.full(len(u),-1); eo=np.full(len(u),np.nan)
for w in (3,2,1,0): t=np.minimum(s+w,T-1); ok=np.isfinite(P[t,u.j.values])&~((DV[t,u.j.values]==0)&(SRC[u.j.values]==1))&(s+w<T); i=np.where(ok,t,i); eo=np.where(ok,np.where((w==0)&u.opn,1/np.maximum(u.g0,1e-9),np.nan),eo)
u["e0"],u["eo"],u["live"]=i,eo,True; u["src"]=SRC[u.j.values]; e=pd.concat([e,u.drop(columns=["opn","g0"])],ignore_index=True)
# results releases: first session whose opening comes after acceptance
k=duckdb.sql(f"select j,et from '{R}/round20/us_text/data/k8.parquet' where items like '%2.02%'").df(); kt=k.et.values.astype("datetime64[s]"); d=kt.astype("datetime64[D]"); f=np.searchsorted(days,d); on=(f<T)&(days[np.minimum(f,T-1)]==d); mn=(kt-d).astype(int)/60; f=np.where(on&(mn>=570),f+1,f); key=np.sort(k.j.values.astype(int)*10000+f)
q=e.j.values*10000+e.e0.values; b=np.searchsorted(key,q,side="right")-1; hit=(b>=0)&(key[np.maximum(b,0)]//10000==e.j.values); e["age"]=np.where(hit,e.e0.values-key[np.maximum(b,0)]%10000,9999)
et=e.et.values.astype("datetime64[s]"); dd=et.astype("datetime64[D]"); e["mn"]=np.where(np.isnat(et),np.nan,(et-dd).astype("f8")/60); sess=np.where(np.isnat(et),-1,np.searchsorted(days,dd)); e["sess"]=sess; e["istd"]=(sess>=0)&(sess<T)&(days[np.clip(sess,0,T-1)]==dd)
fd=(e.g>.97)&(e.mc>=5e7)&(e.mc<2e9)&(e.px>=2)&(e.hsc<.015)&(e.e0>=0)
S=e.e0.values; ts=e.mn.values
rd=(~e.live)&(e.mc>=5e8)&(e.px>=2)&(e.hsc<.005)&e.eo.notna()&((((e.sess==S)&e.istd)&(ts<=540))|((e.sess==S-1)&e.istd&(ts>=955))|(~e.istd&(e.sess==S)))
se=(~e.live)&(e.mc>=5e8)&(e.px>=2)&(e.hsc<.005)&e.eo.isna()&(e.sess==S)&e.istd&(ts>=540)&(ts<=930)
e["fd"],e["rd"],e["se"]=fd,rd,se; o=e[(fd|rd|se)&(e.e0>=1200)].copy()
J=np.unique(o.j.values); o["c"]=np.searchsorted(J,o.j.values); Rs=np.load(W/"Rs_new.npy",mmap_mode="r"); r=np.stack([np.array(Rs[:,x]) for x in J],1)
p2=np.load(W/"p2.npz"); ps={int(x):n for n,x in enumerate(p2["js"])}; D2=np.load(W/"p2_DV.npy",mmap_mode="r"); dv=np.full((T,len(J)),np.nan,"f4")
for n,x in enumerate(J): v=np.array((D2[:,ps[x]] if SRC[x]==0 and x in ps else DV[:,x]),"f8"); dv[:,n]=pd.Series(v).rolling(20,min_periods=5).mean().values
o["dv20"]=dv[np.maximum(o.e0.values-1,0),o.c.values]; o["y1"]=np.where(o.e0+1<T,r[np.minimum(o.e0.values+1,T-1),o.c.values],np.nan); o.to_parquet(H/"data/evt.parquet"); np.savez(H/"data/pre.npz",r=r,J=J)
y=days[o.e0.values].astype("datetime64[Y]").astype(int)+1970; print(pd.crosstab(y,[o.src],values=o.rd,aggfunc="sum").to_string()); print("share with no results release found",(o.age[o.rd]>63).mean().round(3),(o.age[o.fd]>63).mean().round(3)); print(o[["fd","rd","se"]].sum())
