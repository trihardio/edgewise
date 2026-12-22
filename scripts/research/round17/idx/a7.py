"""Design checks of the rule: truncation (causality), random books with the same exits and sizing, stale signals, dropped names, costs."""
from rule import *
import sys
m=load(); f,P,U,sc,g,kw=setup(m); S,E="2005-01-01","2020-01-01"; idx=P["idx"]; rng=np.random.default_rng(17); part=sys.argv[1]
def show(n,e,T): o=odd(e.index); print(n.ljust(24),"odd",row(e,None,o),"even",row(e,None,~o),"\n   ",row(e,T))
if part=="base":
    e,T=run(P,sc,g,S,E,**kw); show("rule",e,T); log("RULE",[stats(e,None,odd(e.index))[k] for k in("cagr","sh")]+[stats(e,None,~odd(e.index))[k] for k in("cagr","sh")]+[stats(e)[k] for k in("cagr","sh","dd")])
    show("2x cost",*run(P,sc,g,S,E,k=2,**kw)); show("fill next close",*run(P,sc,g,S,E,at_close=True,**kw)); show("full size always",*run(P,sc,g,S,E,**{**kw,"scale":None}))
    for d in (5,20,60): show(f"scores {d} sessions old",*run(P,np.vstack([np.full((d,sc.shape[1]),np.nan),sc[:-d]]),g,S,E,**kw))
    r=e.pct_change().fillna(0); rr=r.copy(); rr[r.nlargest(10).index]=0; print("without best 10 days",round(stats((1+rr).cumprod())["cagr"],1))
    T["y"]=T["out"].dt.year; by=(T.pct*T.w).groupby(T.j).sum().sort_values(); n5=max(1,int(np.ceil(.05*len(by)))); print("names",len(by),"sum of weighted % all/without best 5% names",round(by.sum(),1),round(by[:-n5].sum(),1),"mean % trade w/o them",round(T[~T.j.isin(by.index[-n5:])].pct.mean(),2)); print("exits",T.groupby("why").pct.agg(["size","mean"]).round(1).T.to_dict())
    yr=e.groupby(e.index.year).last(); print("by year",(100*(yr/yr.shift(1).fillna(1e8)-1)).round(0).astype(int).to_dict()); e.to_frame("eq").to_parquet("cache/design_eq.parquet"); T.to_parquet("cache/design_trades.parquet")
if part=="rand":
    u=U.to_numpy(); out=[]
    k2={**kw,"keep":10**5,"maxhold":35}
    for i in range(200):
        e,T=run(P,np.where(u,rng.random(u.shape),np.nan),g,S,E,**k2); o=odd(e.index); out.append((stats(e,None,o)["cagr"],stats(e,None,~o)["cagr"],stats(e)["cagr"],stats(e)["sh"],T.pct.mean()))
    print(pd.DataFrame(out,columns="odd even all sh mean".split()).quantile([.05,.5,.95,1]).round(2).to_string())
if part=="drop":
    out=[]
    for i in range(60):
        s=sc.copy(); s[:,rng.random(s.shape[1])<1/3]=np.nan; e,_=run(P,s,g,S,E,**kw); out.append((stats(e)["cagr"],stats(e)["sh"],stats(e)["dd"]))
    print("a random third of the names removed, 60 draws"); print(pd.DataFrame(out,columns="cagr sh dd".split()).quantile([0,.05,.5,.95]).round(2).to_string())
if part=="trunc":
    bad=0; ds=sorted(rng.choice(np.where((idx>="2005-01-01")&kw["look"])[0],20,replace=False))
    for d in ds:
        mm={k:(v.iloc[:d+1] if hasattr(v,"iloc") else v) for k,v in m.items() if k in ("O","H","L","C","V","R","D","X")}
        f2=feats(mm); s2=setup(mm)[3][-1]; a=sc[d]; same=np.allclose(a,s2,equal_nan=True,atol=1e-6) and abs(mm["br50"].iloc[-1]-m["br50"].iloc[d])<1e-9; bad+=not same
    print("truncation test: decision days",len(ds),"mismatches",bad)

if part=="near":
    rows=[]
    for n,k in {"rule":{},"N8":dict(N=8,keep=20),"N12":dict(N=12,keep=30),"keep20":dict(keep=20),"keep35":dict(keep=35),"trail3":dict(trail=3),"trail5":dict(trail=5),"trail6":dict(trail=6),"risk.75":dict(risk=.0075),"risk1.5":dict(risk=.015,wmax=.15),"cap2":dict(gmax=2),"no cap":dict(group=None),"open risk 5%":dict(openrisk=.05),"look every 5 +2":dict(look=None,every=5,offset=2)}.items():
        e,T=run(P,sc,g,S,E,**{**kw,**k}); o=odd(e.index); a,b,c=stats(e,None,o),stats(e,None,~o),stats(e,T); log("A7n:"+n,(a["cagr"],a["sh"],b["cagr"],b["sh"],c["cagr"],c["sh"],c["dd"])); rows.append([n,a["cagr"],a["sh"],b["cagr"],b["sh"],c["cagr"],c["sh"],c["dd"],c["n_yr"],c["mean"],c["win"],c["be"],c["days"],c["expo"]])
    for n,uu in {"5bn+ only":m["liq"],"1-5bn only":m["mid"]}.items():
        e,T=run(P,np.where(uu.to_numpy(),zmix(f,SCORE,uu&U),np.nan),g,S,E,**kw); o=odd(e.index); a,b,c=stats(e,None,o),stats(e,None,~o),stats(e,T); log("A7n:"+n,(a["cagr"],a["sh"],b["cagr"],b["sh"],c["cagr"],c["sh"],c["dd"])); rows.append([n,a["cagr"],a["sh"],b["cagr"],b["sh"],c["cagr"],c["sh"],c["dd"],c["n_yr"],c["mean"],c["win"],c["be"],c["days"],c["expo"]])
    print(pd.DataFrame(rows,columns="name odd sh even sh all sh dd n_yr mean win be days expo".split()).round(2).to_string(index=False))
