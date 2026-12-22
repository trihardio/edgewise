"""Families as exposure frames (5 indexes), each averaged over every version (no picking), then mixed at equal risk and held in leveraged funds."""
from s5 import *
from ml import walk
import pickle
EQ=["NDX","SOX","SPX"]; SUB=[U,["NDX","SOX","SPX","GLD"],["NDX","LTB","GLD"]]
def weekly(E):
    w=pd.Series(P.index.to_period("W"),P.index); return E.where(w.ne(w.shift(1)),np.nan).ffill().fillna(0)
def fam_dm():
    iv=1/pd.DataFrame({u:ew(P[u],60) for u in U}); ok=P[U].notna().rolling(260).min().fillna(0); o=[]
    for lb in([252],[21,63,126,252],[63,126],[126,252]):
        m=mom(lb).where(ok>0,-1)
        for us in SUB:
            mm=m[us]
            for k in(1,2,9): o.append(pvol(weekly((((mm.rank(axis=1,ascending=False)<=k)&(mm>0))*iv[us]).reindex(columns=U).fillna(0).astype(float)),.2))
    return sum(o)/len(o)
def fam_dip():
    o=[]
    for u in EQ:
        b=ibs(MAP[u][0]); r2=rsi(I[u],2); v=(.2/ew(P[u])).clip(upper=2)
        s=sum((b<x)*1. for x in(.1,.2,.3))/3*.5+((b<.2)&(r2<20))*.5; o.append((s*v).rename(u))
    return pd.concat(o,axis=1).reindex(columns=U).fillna(0)
def fam_ml():
    E=pd.DataFrame(0.,P.index,U); n=0
    for us in(("NDX",),("SPX",),("SOX",),("NDX","SPX","SOX")):
        for lam in(1000,5000,20000):
            pr,_=walk(us,lam=lam,first=2000)
            for u in us: E[u]+=(pr[u]*252**.5/ew(P[u])*252**.5).clip(0,6)*.2/1/6
    return E
def fam_trend():
    o=pd.DataFrame(0.,P.index,U)
    for u in U:
        v=(.2/ew(P[u])).clip(upper=3); o[u]=v*(sum(hyst(I[u],n,.02) for n in(100,150,200,250))/4 if u in("LTB","GLD") else sum(hyst(I[u],n,.02) for n in(100,150,200,250))/8+signals(u)["un_or_sma"]/2)
    return o/2
def equal_risk(E):
    """Scale a family by its own past volatility (expanding, causal) to 20% a year."""
    r=(E.shift(1).fillna(0)*(RU.fillna(0).sub(P["cash"],axis=0).where(RU.notna(),0))).sum(axis=1); v=(r**2).loc["1995":].expanding(500).mean()**.5*252**.5
    return E.mul((.2/v).reindex(P.index).shift(1).ffill().fillna(0),axis=0)
def cap_book(E,k,tvmax,step=.2,full=False):
    E=E*k; x=pvol(E,tvmax); s=(x.sum(axis=1)/E.sum(axis=1).replace(0,np.nan)).clip(upper=1).fillna(0); E=E.mul(s,axis=0)
    need=(E/CAPM).sum(axis=1); E=E.div(need.clip(lower=1),axis=0); return pd.DataFrame({FUND[u]:snap(E[u],step)/CAPM[u] for u in U})
if __name__=="__main__":
    f={"dm":fam_dm(),"dip":fam_dip(),"ml":fam_ml(),"tr":fam_trend()}; f={k:equal_risk(v) for k,v in f.items()}; pickle.dump(f,open(HERE/"data/fam.pkl","wb"))
    rows=[]; RR={}
    def go(n,E,k,tv,pr=True):
        r,t=run_open(cap_book(E,k,tv)); z=st(r,"2004"); rows.append(("ens",f"{n} k{k} cap{tv}","2004",z)); RR[n,k,tv]=r
        if pr: print(f"{n} k{k} cap{tv}".ljust(26),list(z.values()),"04-12",st(r,"2004","2012")["sh"],"13-18",st(r,"2013","2018")["sh"],"19-26",st(r,"2019")["sh"],"to",round(t["2004":].mean()*252))
    for k in f: go(k,f[k],1,.4)
    print(pd.DataFrame({k:RR[k,1,.4]["2004":] for k in f}).corr().round(2).to_string())
    for c in(["dm","dip"],["dm","ml"],["dm","dip","ml"],["dm","dip","ml","tr"],["dip","tr"]):
        E=sum(f[k] for k in c)/len(c)
        for k,tv in((1,.4),(1.5,.4),(2,.5),(3,.6)): go("+".join(c),E,k,tv)
    log(rows)
    r=RR["dm+dip+ml+tr",1.5,.4]; print(years(r["2004":]).round(0).astype(int).to_dict())
