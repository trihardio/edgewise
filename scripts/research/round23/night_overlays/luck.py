"""Overlooked as overlay: orders, commissions, order against the closing auction, shuffled ranks, random releases. -> data/luck.npz"""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
import numpy as np, pandas as pd
O=Path(__file__).resolve().parent; P=O.parents[1]/"round22/review_refill"; sys.path.insert(0,str(P))
src=(P/"overlooked.py").read_text(encoding="utf-8").split("r, v = account(")[0]; g={"__name__":"x","__file__":str(P/"overlooked.py")}; LOG=[]
a,b="                        cash -= x\n","                cash += x * (1 - COST[i])\n"; assert src.count(a)==1 and src.count(b)==1
src=src.replace(a,a+"                        LOG.append((d, J[i], i, x / (cash + x + val), 1))\n").replace(b,b+"                LOG.append((d, J[i], i, x / eq, -1))\n"); g["LOG"]=LOG; exec(compile(src,"ov","exec"),g)
t=g["t"]; print("columns",list(t.columns)); yr=g["yr"]; HS=t.s.to_numpy(); g["COST"]=.25*HS+.0005; ch=g["ch"]|{2015:g["ch"][2016]}; r,v=g["account"](ch,g["S0"]); L=pd.DataFrame(LOG,columns="d j i w side".split()); L=L[yr[L.d]>=2016]
q=L.groupby(["d","j","side"]).agg(w=("w","sum"),i=("i","first")).reset_index(); n=len(q)/11; print(f"picks {len(L)//2} lots, {q[q.side==1].shape[0]} buys on {q[q.side==1].d.nunique()} days, {q[q.side==1].j.nunique()} companies; orders a year {n:.0f}; middle order {100*q.w.median():.2f}% of the book")
dvc=[c for c in t.columns if c in ("dv","dv20","dv60","adv","money")]
for acct in (1e5,3e5,1e6):
    us=.372*acct; bk=us/3; usd=q.w*bk; com=np.maximum(.35,0).sum()/11 if False else .35*n; out=f"account ${acct:,.0f}: middle order ${usd.median():,.0f}, smallest commissions {100*com/us:.2f}% a year of the US money"
    if dvc: dv=np.nan_to_num(t[dvc[0]].to_numpy()[q.i]); dv=np.exp(dv) if np.nanmax(dv)<40 else dv; out+=f", order over a quarter of the usual closing auction {100*(usd>.25*.069*dv).mean():.0f}%, unknown {100*(dv<=0).mean():.0f}%"
    print(out)
o={"real":r,"v_real":v}; sc0=g["sc"].copy(); E1=g["E1"]; ok=(E1>=0); rng=np.random.default_rng(3); H=g["hedge"]; res=[]
yq=yr[np.maximum(E1,0)]*4+0; m=yr>=2016
f=lambda x:(252e2*(x-g["BILL"])[m].mean(),(x-g["BILL"])[m].mean()/x[m].std()*252**.5); print("real over bills, hedged",np.round(f(H(r,v)),2))
for k in range(20):
    s=sc0.copy(); 
    for y in np.unique(yq): z=np.flatnonzero((yq==y)&ok&np.isfinite(sc0)); s[z]=sc0[rng.permutation(z)]
    g["sc"]=s; LOG.clear(); g["Q"]=None; a_,b_=g["account"](ch,g["S0"]); o[f"r{k}"],o[f"v{k}"]=a_,b_; res.append(f(H(a_,b_)))
res=np.array(res); print("20 shuffled rankings, over bills a year: mean %.1f best %.1f; Sharpe mean %.2f best %.2f"%(res[:,0].mean(),res[:,0].max(),res[:,1].mean(),res[:,1].max())); np.savez(O/"data/luck.npz",**o)
