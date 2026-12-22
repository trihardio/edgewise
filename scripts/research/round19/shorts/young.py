"""Young-coin book: short young perps that are in a downtrend near their all-time low. Grid, 1x gross short, hedge options."""
from base import *
import itertools
def build(L, a=5, b=180, facs=("ddlo","ma20"), q=.25, H=7, minqv=2e6, cap=.10, minn=8, side=-1, iv=True):
    U=(L.age>=a)&(L.age<b)&(L.qv>=minqv)
    S=sum(L.F[f].replace([np.inf,-np.inf],np.nan).where(U).rank(axis=1,pct=True) for f in facs)
    rk=S.rank(axis=1,pct=True).where((S.notna().sum(axis=1)>=minn),axis=0)
    m=(rk<=q) if side<0 else (rk>1-q)
    w=(1/L.vol if iv else L.vol*0+1).where(m)
    w=w.div(w.sum(axis=1),axis=0).clip(upper=cap).fillna(0)   # what the cap cuts stays in cash
    return (side*w).rolling(H,min_periods=1).mean().where(L.live,0)
def hedge(L,W,how):
    W=W.copy(); g=-W.sum(axis=1)
    if how=="btc": W["binance:BTCUSDT"]+=g
    if how=="alt":
        A=(L.big&(L.age>180)&(L.qv.rank(axis=1,ascending=False)<=40)).astype(float); A=A.div(A.sum(axis=1),axis=0).rolling(7,min_periods=1).mean().where(L.live,0).fillna(0)
        W=W+A.mul(g,axis=0)
    return W
if __name__=="__main__":
    L=Lab(); rows=[]; keep={}
    SETS={"none":("age",),"ddlo":("ddlo",),"ma20":("ma20",),"ddlo+ma20":("ddlo","ma20"),"ddlo+ma20+r14+clv":("ddlo","ma20","r14","clv")}
    for (nm,fs),b,q,H in itertools.product(SETS.items(),(90,180,365),(.25,.5),(3,7,14)):
        if nm=="none" and q==.25: continue
        W=build(L,b=b,facs=fs,q=q if nm!="none" else 1.0,H=H)
        for hd in ("no","btc","alt"):
            x=L.pnl(hedge(L,W,hd)); keep[(nm,b,q,H,hd)]=x.astype(np.float32)
            s=stat(x,"2021-01-01"); s2=stat(L.pnl(hedge(L,W,hd),2),"2021-01-01")
            rows.append((nm,b,q,H,hd,*[round(s[k],2) for k in("cagr","sr","dd")],round(s2["sr"],2),years(x["2021":])))
    pd.to_pickle(keep,HERE/"out/young_grid.pkl")
    t=pd.DataFrame(rows,columns="set b q H hedge cagr sr dd sr2x yrs".split()); t.to_csv(HERE/"out/young_grid.csv",index=False)
    print(len(t)); print(t.groupby(["set","hedge"])[["cagr","sr","dd","sr2x"]].median().round(2))
    print(t.sort_values("sr",ascending=False).head(12).to_string(index=False))
