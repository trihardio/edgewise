"""Attack the engine: fixed version dm+dip k4 cap0.8 (the last pick) and the rolling pick. Costs, fills, placebo, static holding, other universes."""
from roll import *
import time
rng=np.random.default_rng(19)
A0="2001"
fs={k:v.loc[A0:] for k,v in f.items()}
def mk(d,p,k=4,tv=.8): return cap_book((d+p)/2,k,tv)
def show(n,r,rows): z=st(r,"2004"); rows.append(("attack",n,"2004",z)); print(n.ljust(34),list(z.values()),"19+",st(r,"2019")["sh"])
if __name__=="__main__":
    rows=[]; W0=mk(fs["dm"],fs["dip"]); r0,t0=run_open(W0); show("engine k4",r0,rows)
    print("mean weight",W0["2004":].mean().round(2).to_dict(),"cash",round(1-W0["2004":].sum(axis=1).mean(),2),"turnover/yr",round(t0["2004":].mean()*252))
    for c in(.001,.002): show(f"cost {c*1e4:.0f}bp a side",run_open(W0,c)[0],rows)
    show("fill at next close",run(W0,2)[0],rows); show("fill at same close (not tradable)",run(W0,1)[0],rows)
    show("one more day late, open",run_open(W0.shift(1).fillna(0))[0],rows)
    for a in("dm","dip"): show(f"{a} alone k4",run_open(cap_book(fs[a],4,.8))[0],rows)
    m=W0["2004":].mean(); S=pd.DataFrame({c:m[c] for c in W0},index=W0.index); show("static, same mean weights",run_open(S)[0],rows)
    # same volatility: QQQ and 60/20/20 held with a constant leverage
    v=st(r0,"2004")["vol"]
    for n,b in(("QQQ",R["NDX"]),("SPY",R["SPX"]),("mix of means",(S*R[S.columns]).loc[A0:].sum(axis=1)+(1-S.sum(axis=1))*R["cash"].loc[A0:])):
        L=v/st(b,"2004")["vol"]; x=(L*b-(L-1)*(R["cash"]+.015/252)-.009/252).loc["2004":]; show(f"{n} held at the same vol, {L:.1f}x",x,rows)
    t=time.time(); res=[]; res2=[]; n=len(fs["dip"])
    for i in range(200):
        s=int(rng.integers(60,n-60)); q=pd.DataFrame(np.roll(fs["dip"].to_numpy(),s,axis=0),fs["dip"].index,U); z=st(run_open(mk(fs["dm"],q))[0],"2004"); res.append((z["cagr"],z["sh"],z["dd"]))
        q2=pd.DataFrame(np.roll(W0.to_numpy(),s,axis=0),W0.index,W0.columns); z=st(run_open(q2)[0],"2004"); res2.append((z["cagr"],z["sh"],z["dd"]))
    z0=st(r0,"2004")
    for nm,x in(("dips at random dates",np.array(res)),("whole book time-shifted",np.array(res2))): print(nm,"5/50/95 pct cagr",np.percentile(x[:,0],[5,50,95]).round(1),"sharpe",np.percentile(x[:,1],[5,50,95]).round(2),"dd",np.percentile(x[:,2],[5,50,95]).round(0),"share at or above engine: sharpe",(x[:,1]>=z0["sh"]).mean(),"cagr",(x[:,0]>=z0["cagr"]).mean())
    print(round(time.time()-t),"s"); log(rows)
