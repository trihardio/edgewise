"""The chained picks again under worse assumptions, and against random pairs."""
import eng as E, numpy as np, pandas as pd, pickle, sys, roll
tb=E.tbill(); perps=("bn","by","hl"); g=pickle.load(open("data/grid.pkl","rb")); base,pick=roll.chain(g)
z=pd.DataFrame({k:E.stats(v[0]["2022":],tb) for k,v in g.items()}).T; print("all",len(z),"settings 2022-26: excess min/median/max",z["xs"].min(),z["xs"].median(),z["xs"].max(),"| sharpe",z["sr"].min(),z["sr"].median(),z["sr"].max(),"| worst dd",z["dd"].max())
base.to_frame("ret").to_parquet("data/chain_base.parquet")
SG={"s7":E.simple(perps,7),"s14":E.simple(perps,14),"s30":E.simple(perps,30),"v30":E.fit_predict(list(perps),30)[0]}
def again(A,log=None,**k):
    r,done=[],{}
    for y,(s,sl,h,l,sw) in pick.items():
        key=(s,sl,h,l,sw)
        if key not in done: 
            lg=[] if log is not None else None; done[key]=E.run(A,E.lay(A,SG[s]),tb,"2020-03-01","2026-12-21",slots=sl,hold=h,leave=l,swap=sw,log=lg,**k)[0]
            if log is not None: log[key]=lg
        r.append(done[key][str(y)])
    return pd.concat(r)
def out(n,x): print(f"{n:38s}",list(E.stats(x,tb).values()),list(E.years(x).values()),"ex21 xs",E.stats(x["2022":],tb)["xs"],flush=True)
if __name__=="__main__":
    A=roll.arrays(perps=perps); out("base",again(A)); out("2x costs",again(A,k=2)); out("3x costs",again(A,k=3)); out("one day late",again(A,lag=1)); out("forced close costs 10%",again(A,pen=.10))
    out("crash -40%: lose 5%",again(A,adl=(.4,.05))); out("crash -30%: lose 10%",again(A,adl=(.3,.10))); out("idle money earns 0",again(A,idle=0))
    for a in (1e5,3e5,1e6,3e6): out(f"account ${a:,.0f}, 1% of volume",again(A,aum=a))
    for i in range(6): out(f"random pairs {i}",E.run(A,E.lay(A,SG["s14"]),tb,"2021-01-01","2026-12-21",slots=20,hold=40,rand=i,gross=.75)[0])
    del A
    out("margin 1:2",again(roll.arrays(perps=perps,rho=.5))); out("margin 1:1",again(roll.arrays(perps=perps,rho=1.0)))
    out("margin 1:10 (one unified account)",again(roll.arrays(perps=perps,rho=.1)))
    out("no Gate",again(roll.arrays(("spot","bs"),perps))); out("no Hyperliquid",again(roll.arrays(perps=("bn","by")))); out("Binance perp only",again(roll.arrays(perps=("bn",)))); out("Binance spot only",again(roll.arrays(("spot",),perps)))
