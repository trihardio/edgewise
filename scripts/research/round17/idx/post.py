"""After the read: description only, nothing here chooses anything. Where the sealed gain came from, the account under the 5% open-risk
cap, v10's sealed trades, and the overlap of the two books (design first, sealed labelled as after-the-fact)."""
from rule import *
from v10 import v10_signals, run_v10
import sys
if sys.argv[1]=="desc":
    e=pd.read_parquet("out/sealed_eq.parquet")["eq"]; T=pd.read_parquet("out/sealed_trades.parquet"); T["c"]=T.pct*T.w; T["r"]=T.pct/(400*T.atr); T["y"]=T["out"].dt.year
    print("mean R",round(T.r.mean(),3),"trades",len(T),"names",T.sym.nunique()); print(T.nlargest(8,"c")[["in","out","sym","pct","w","days"]].round(3).to_string(index=False))
    by=T.groupby("sym").c.sum().sort_values(); n=int(np.ceil(.05*len(by))); print("best 5% names",n,"share of summed gain",round(by[-n:].sum()/by.sum(),2),"mean % w/o them",round(T[~T.sym.isin(by.index[-n:])].pct.mean(),2),"mean R w/o",round(T[~T.sym.isin(by.index[-n:])].r.mean(),3)); print(by[-n:].round(1).to_dict())
    r=e.pct_change().fillna(0); x=r[r.index.year!=2025]; print("CAGR without 2025",round(stats((1+x).cumprod())["cagr"],1),"without 2021 and 2025",round(stats((1+r[~r.index.year.isin([2021,2025])]).cumprod())["cagr"],1)); s=r[r.index>="2022-12-01"]; print("Yahoo panel from 2022-12",{k:round(v,2) for k,v in stats((1+s).cumprod()).items()})
    print(T.groupby("why").pct.agg(["size","mean"]).round(1).T.to_dict()); D=pd.read_parquet("cache/design_trades.parquet"); print("design mean R",round((D.pct/(400*D.atr)).mean(),3))
else:
    sealed=sys.argv[1]=="sealed"; m=load(sealed=sealed); S,E=("2020-01-01","2026-12-12") if sealed else ("2005-01-01","2020-01-01"); f,P,U,sc,g,kw=setup(m); e,T=run(P,sc,g,S,E,**kw)
    if sealed: a,b=run(P,sc,g,S,E,openrisk=.05,**kw); print("5% open-risk cap",row(a,b)); log("POST: sealed openrisk5",[np.nan]*4+[stats(a)[k] for k in("cagr","sh","dd")])
    for un,u in (("5bn",m["liq"]),("1bn",m["liq"]|m["mid"])):
        v,V=run_v10(P,v10_signals(m,P,u,m["bull"]),S,E,seed=0); V["sym"]=m["C"].columns[V.j]; V["c"]=V.pct*V.w; r=pd.DataFrame({"a":e.pct_change(),"b":v.pct_change()}).fillna(0); c=(1+r.mean(axis=1)).cumprod()
        print("v10",un,row(v,V),"corr",round(r.corr().iloc[0,1],2),"\n   half and half",row(c,None)); by=V.groupby("sym").c.sum().sort_values(); print("   top trades",V.nlargest(4,"c")[["sym","pct","w"]].round(2).values.tolist(),"share of best 5% names",round(by[-int(np.ceil(.05*len(by))):].sum()/by.sum(),2),"by year",{int(y):round(float(z)) for y,z in (100*((1+r.b).groupby(r.index.year).prod()-1)).items()})
    if sealed:
        t=len(P["idx"])-1; s=sc[t]; o=np.argsort(-np.nan_to_num(s,nan=-1))[:10]; print("breadth",round(float(m["br50"].iloc[-1]),2),"last top 10",P["idx"][t].date(),[m["C"].columns[j][4:] for j in o])
