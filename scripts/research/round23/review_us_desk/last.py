"""Saved returns, the keep rule's own noise, green days."""
from r6 import *
z=np.load(H/"data/r7.npz"); m=(yr>=2016)&(days<=np.datetime64("2026-12-21"))
for n,k in (("returns_us_desk_without_engine_rebuilt","mine"),("returns_us_desk_rebuilt","eng"),("returns_us_desk_without_engine_compounding","grow"),("returns_us_desk_compounding","eng_grow")): pd.DataFrame({"date":days[m],"ret":z[k][m]}).to_csv(H/f"{n}.csv",index=False)
fd,rd,se=pack(); a=rd[(rd.w>0)&(yr[rd.e0]>=2016)].copy(); a["x"]=100*(1/a.eo-1-.0025); mo=days[a.e0].astype("datetime64[M]").astype(int)%12+1; a["y"]=yr[a.e0]; h=a[mo<=6].groupby("y").x.agg(["size","mean"]).round(2); print("January to June: trades and mean after 25 bps\n",h.T.to_string()); g=np.random.default_rng(1); D=[v.x.values for _,v in a.groupby("e0")]; r=[]
for _ in range(4000):
    o=[];n=0
    while n<200: v=D[g.integers(len(D))]; o.append(v); n+=len(v)
    r.append(np.concatenate(o).mean())
r=np.array(r); print("200 trades drawn by whole days: under +0.20%% in %.0f%% of draws, under 0 in %.0f%%"%(100*(r<.2).mean(),100*(r<0).mean())); print("if the true mean were 0: over +0.20%% in %.0f%%"%(100*(r-a.x.mean()>.2).mean()))
for k in ("mine","eng"): s=pd.Series(1+z[k][m],pd.DatetimeIndex(days[m].astype("datetime64[ns]"))); w,q=s.resample("W").prod()-1,s.resample("ME").prod()-1; print(k,"green days %.0f weeks %.0f months %.0f, worst day %.1f month %.1f"%(100*(s>1).mean(),100*(w>0).mean(),100*(q>0).mean(),100*(s.min()-1),100*q.min()),"beta SPY",np.round(np.cov(z[k][m],spy[m])[0,1]/spy[m].var(),2))
