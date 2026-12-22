"""Route C: after a close at the upper (ARA) or lower (ARB) limit. Buy next open unless it opens at the upper limit; sell at the
close h sessions on (first bar not locked down). Net of fees and one tick a side. Tier 1bn+. Pre-2015 opens are close copies: a
2015-19 column shows the clean years."""
from book import *
m=load(); f=feats(m); P=prep(m); idx=P["idx"]; C=P["C"]; O=P["O"]; Cf=P["Cf"]
U=((m["liq"]|m["mid"]).shift(1).fillna(False).astype(bool)).to_numpy()
day=((idx-w1.DAY0).days).to_numpy(); n,s=C.shape
ref=np.vstack([np.full(s,np.nan),Cf[:-1]]); ev={k:np.zeros((n,s),bool) for k in ("ARA close","ARA first","ARB close","ARB first")}
for t in range(1,n):
    ara,arb=w1.limits(np.full(s,day[t]),np.nan_to_num(ref[t],nan=1.0)); r=C[t]/ref[t]; tr=P["tick"][t-1]
    ev["ARA close"][t]=(r>=1+ara/100-tr-.001)&U[t]; ev["ARB close"][t]=(r<=1-arb/100+tr+.001)&U[t]
for a in ("ARA","ARB"): ev[a+" first"]=ev[a+" close"].copy(); ev[a+" first"][1:]&=~ev[a+" close"][:-1]
bull=m["bull"].to_numpy(); rows=[]
for k,M in ev.items():
    tt,jj=np.where(M&(idx>="2005-01-01")[:,None])
    for h in (1,3,5,10,20):
        rec=[]; skip=0
        for t,j in zip(tt,jj):
            if t+1+h>=n or not np.isfinite(O[t+1,j]): continue
            if P["ara"][t+1,j]: skip+=1; continue
            x=t+h
            while x<n-1 and (P["nosell"][x,j] or not np.isfinite(C[x,j])): x+=1
            tk=P["tick"][t+1,j]; rec.append((t,100*(Cf[x,j]*(1-P["tick"][x,j])*(1-SELL_FEE)/(O[t+1,j]*(1+tk)*(1+BUY_FEE))-1)))
        d=pd.DataFrame(rec,columns=["t","p"]); q=odd(idx[d.t]); y=idx[d.t].year>=2015
        tst=lambda x: x.p.mean()/(x.groupby("t").p.mean().std()/np.sqrt(x.t.nunique()))
        rows.append([k,h,len(d),skip,d.p[q].mean(),tst(d[q]),d.p[~q].mean(),tst(d[~q]),d.p[y].mean(),d.p.median(),100*(d.p>0).mean(),d.p[bull[d.t]].mean()]); 
R=pd.DataFrame(rows,columns="event h n locked odd t_o even t_e y15_19 med win bull".split()).round(2); R.to_csv("out/routeC.csv",index=False); print(R.to_string(index=False))
