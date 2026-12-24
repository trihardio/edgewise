"""How much of the move happens between the close before the news and our fill at the next open? Filing Drift and Insider picks, by hour of acceptance."""
from us import *
import fd, ins
L,_=fd.load(); own=np.load(D/"rel_age.npy"); j,i=L["j"].astype(int),np.maximum(L["i"],0); y=yr[i]; r=np.array([RX[a,b] for a,b in zip(i,j)],"f8"); ov=(1+r)*L["eo"]-1; iw=IWM[i]; t=pd.read_parquet(RR/"round21/filing_drift_2/data/times.parquet"); et=pd.to_datetime(t.et); hr=np.full(len(j),np.nan); hr[:len(et)]=et.dt.hour.values+et.dt.minute.values/60
F=B=None; base=L["ok"]&(y>=2014)&np.isfinite(ov)&(L["mc"]>=5e7)&(L["mc"]<2e9)
for bn,(lo,hi) in BANDS.items():
    for c in (.98,.9,0):
        for nm,m in (("fresh",~(np.nan_to_num(own,nan=-1)>=3)),("stale",np.nan_to_num(own,nan=-1)>=3)):
            k=base&(L["mc"]>=lo)&(L["mc"]<hi)&(L["g"]>c)&m&(hr>=16); print("filing",bn,f">{c}",nm,f"accepted after 16:00: {k.sum()} close to next open {100*ov[k].mean():+.2f}% median {100*np.median(ov[k]):+.2f} t {ov[k].mean()/ov[k].std()*k.sum()**.5:+.1f}",end=" | "); k=base&(L["mc"]>=lo)&(L["mc"]<hi)&(L["g"]>c)&m&(hr<9.5); print(f"before 9:30: {k.sum()} {100*ov[k].mean():+.2f}")
k=base&(L["mc"]<3e8)&(L["g"]<.02)&(hr>=16); print("filing, worst 2%",k.sum(),f"{100*ov[k].mean():+.2f}")
x,B=ins.load(); h=pd.read_parquet(D/"ins_hr.parquet").hr.values; i,jj=x.i.values.astype(int),x.j.values.astype(int); r=np.array([RX[min(a,T-1),b] for a,b in zip(i,jj)],"f8"); ov=(1+r)*x.eo.values-1; q=np.nan_to_num(x.q5.values,nan=-1); y=yr[np.minimum(i,T-1)]
for lo,hi in ((.95,1.01),(.9,.95),(.7,.9),(.3,.7),(0,.3)): k=x.ok.values&(q>=lo)&(q<hi)&(h>=16)&np.isfinite(ov); print("insider score",lo,hi,k.sum(),f"close to next open {100*ov[k].mean():+.2f}% median {100*np.median(ov[k]):+.2f}")
k=x.ok.values&(q>=.9)&(h>=16)&np.isfinite(ov); print("by year",{int(u):(int((k&(y==u)).sum()),round(100*ov[k&(y==u)].mean(),1)) for u in range(2013,2027)}); print("by size",{n:(int((k&(x.mc.values>=a)&(x.mc.values<b)).sum()),round(100*ov[k&(x.mc.values>=a)&(x.mc.values<b)].mean(),2)) for n,a,b in (("<100m",0,1e8),("100-300m",1e8,3e8),("300m-1bn",3e8,1e9),("1-5bn",1e9,5e9))}); print("by gap-free check: same stocks, the night before",round(100*np.nanmean([((1+RX[a-1,b])*arr('O')[a-1,b]-1) if np.isfinite(arr('O')[a-1,b]) else np.nan for a,b in zip(i[k][:800],jj[k][:800])]),2),"the night after",round(100*np.nanmean([((1+RX[min(a+1,T-1),b])*arr('O')[min(a+1,T-1),b]-1) if np.isfinite(arr('O')[min(a+1,T-1),b]) else np.nan for a,b in zip(i[k][:800],jj[k][:800])]),2))
