"""Does 'fresh only' hold on other scores and fills? Round 20's fill; the round 21 reviewer's own blind model; costs; size; each age bucket by year; a placebo clock (any other 8-K)."""
from us import *
import fd; from hedge import hedge, full
own=np.load(D/"rel_age.npy"); L,_=fd.load(); B=fd.book(L); F=B.fwd(21); y=yr[np.maximum(L["i"],0)]; p=L["ok"]&(L["mc"]>=5e7)&(L["mc"]<2e9)&(L["g"]>.97)&(y>=2014)&np.isfinite(F)
k8=pd.read_parquet(RR/"round20/us_text/data/k8.parquet",columns=["j","k","items","am"]); o8=k8[~k8["items"].str.contains("2.02",regex=False)&(k8.k>0)].sort_values(["j","k"]); key=o8.j.values.astype("i8")*10000+o8.k.values; q=L["j"].astype("i8")*10000+L["a"].astype("i8")+1; a0=np.maximum(np.searchsorted(key,q,"right")-1,0); oth=np.where((o8.j.values[a0]==L["j"])&(q-key[a0]<=63)&(q>=key[a0]),q-key[a0],np.nan)
b=[("none",np.isnan(own)),("0",own==0),("1",own==1),("2",own==2),("3-5",(own>=3)&(own<6)),("6-10",(own>=6)&(own<11)),("11+",own>=11)]
print("picks over .97, 21 sessions over IWM, by age of the results release:"); [print(f"  {n:5s} n {int((p&m).sum()):5d} mean {100*F[p&m].mean():+.1f} median {100*np.median(F[p&m]):+.1f} up {100*(F[p&m]>0).mean():.0f}%  days {len(np.unique(L['i'][p&m]))}") for n,m in b]
print("  placebo, age of any other 8-K:"," ".join(f"{n}: {100*F[p&m].mean():+.1f} ({int((p&m).sum())})" for n,m in (("none",np.isnan(oth)),("0-2",oth<=2),("3-10",(oth>=3)&(oth<11)),("11+",oth>=11))))
st=own>=3; print("  fresh minus stale by year:",{int(u):(int((p&st&(y==u)).sum()),round(100*(F[p&~st&(y==u)].mean()-F[p&st&(y==u)].mean()),1)) for u in range(2014,2027)})
al=L["ok"]&(L["mc"]>=5e7)&(L["mc"]<2e9)&(y>=2014)&np.isfinite(F); print("  whole band, slope of return on score rank: fresh",np.round(100*np.polyfit(L["g"][al&~st],F[al&~st],1)[0],2),"stale",np.round(100*np.polyfit(L["g"][al&st],F[al&st],1)[0],2)); [print(f"  score {lo}-{hi}: fresh {100*F[al&~st&(L['g']>lo)&(L['g']<=hi)].mean():+.2f} stale {100*F[al&st&(L['g']>lo)&(L['g']<=hi)].mean():+.2f}") for lo,hi in ((0,.02),(.02,.1),(.1,.5),(.5,.9),(.9,.97),(.97,1))]
rows=[]
def both(tag,B,L,own,**kw):
    M,I=fd.grid(B,L,**kw); r=chain(M,pick(M)); M2,I2=fd.grid(B,L,~(np.nan_to_num(own,nan=-1)>=3),**kw); r2=chain(M2,pick(M2)); s=stats(r); s2=show(tag+" fresh",r2); print(f"      base {s['cagr']:.1f}% Sh {s['sh']:.2f} DD {s['dd']:.0f} |",dl(r2,r),flush=True); rows.append(["fresh check",tag,s2["cagr"],s2["sh"],f"base {s['cagr']:.1f}"]); return r2,r,M2,I2
both("2x costs",B,L,own,cost=2.); Lc=dict(L); Lc["eo"]=np.full(len(L["g"]),np.nan); Bc=fd.book(Lc); both("first close, never the open",Bc,Lc,own)
Lo=dict(L); Bo=fd.book(L); Bo.eo=Bo.eo*(1+L["hs"]); both("two half-spreads at the open",Bo,Lo,own); Bo=fd.book(L); Bo.eo=Bo.eo*(1+2*L["hs"]); both("three half-spreads at the open",Bo,Lo,own)
for d in (2.5e5,1e6): Ld=dict(L); Ld["ok"]=L["ok"]&(L["dv"]>=d); both(f"over ${d/1e6:.2f}m a day",B,Ld,own)
i1=np.minimum(L["i"]+1,T-1); ok=np.isfinite(np.array([RX[a,b_] for a,b_ in zip(i1,L["j"])])); Ll=dict(L); Ll["i"]=i1; Ll["eo"]=np.full(len(i1),np.nan); Ll["ok"]=L["ok"]&ok&(L["i"]+1<T); both("one session late, close",fd.book(Ll),Ll,own)
# round 20's fill and score
e=np.load(RR/"round21/filing_drift_2/data/ev_base.npz"); g=np.load(RR/"round21/filing_drift_2/data/sc_base_full3.npz")["grand"].astype("f8"); i=e["a"].astype(int)+1; ok=np.array([np.isfinite(RX[min(a,T-1),b_]) for a,b_ in zip(i,e["j"])]); Lb=dict(j=e["j"],i=np.minimum(i,T-1),eo=np.full(len(g),np.nan),hs=e["hs"].astype("f8"),g=g,mc=e["mc"],px=e["px"],ok=ok&(e["px"]>=2)&(e["hs"]<.015)&np.isfinite(g)&(i<T)); k2=k8[k8["items"].str.contains("2.02",regex=False)&~k8.am.astype(bool)&(k8.k>0)].sort_values(["j","k"]); key=k2.j.values.astype("i8")*10000+k2.k.values
def age(j,s): q=j.astype("i8")*10000+s.astype("i8"); a0=np.maximum(np.searchsorted(key,q,"right")-1,0); return np.where((k2.j.values[a0]==j)&(q>=key[a0])&(q-key[a0]<=63),q-key[a0],np.nan)
# age at round 21's fill (a decision about the news), not at round 20's later one
both("round 20's fill and score",fd.book(Lb),Lb,age(Lb["j"],L["a"][:len(g)]+1))
# the reviewer's own model
p_,s=np.load(RR/"round21/review_filing_drift_2/data/ev.npz"),np.load(RR/"round21/review_filing_drift_2/data/scores.npz"); sel=np.load(RR/"round21/review_filing_drift_2/data/sel.npz"); u=s["u"]; j,i=p_["j"][u].astype(int),p_["e0"][u].astype(int); ii=np.clip(i,0,T-1); ok=np.array([np.isfinite(RX[a,b_]) for a,b_ in zip(ii,j)]); hs=np.nan_to_num(p_["hs"][u].astype("f8"),nan=.006); print("reviewer's fields",[k for k in p_.files][:24])
Lr=dict(j=j,i=ii,eo=p_["eo"][u].astype("f8"),hs=hs,g=sel["GR"].astype("f8"),mc=p_["mc"][u].astype("f8"),px=np.full(len(u),9.),ok=ok&sel["base"]&(i>0)&(i<T)); r2,r1,M2,I2=both("round 21 reviewer's own model",fd.book(Lr),Lr,age(j,ii))
trial(rows)
