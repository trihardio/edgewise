"""Stack: exposure to each index = sum of weights x simple on/off sleeves, weights refitted each January on earlier data only."""
from sig import *
from scipy.optimize import minimize
MAP={"NDX":("QQQ",),"SOX":("SMH",),"SPX":("SPY",),"LTB":("TLT",),"GLD":("GLD",),"ITB":("IEF",)}
def ibs(t):
    h,l,c=[Y[k][t].reindex(P.index) for k in("High","Low","Close")]; return ((c-l)/(h-l).where(h>l))
def ew(r,s=32): return (r**2).ewm(span=s).mean()**.5*252**.5
def sleeves():
    S={}
    for u in("NDX","SOX","SPX"):
        g=signals(u); b=(ibs(MAP[u][0])<.2).astype(float); vs=(.20/ew(P[u])).clip(upper=2)
        S[u,"base"]=vs; S[u,"sma"]=g["sma200"]*vs; S[u,"un"]=g["un_or_sma"]*vs; S[u,"dip"]=b*vs; S[u,"vrp"]=g["vrp>0"].fillna(0)*vs; S[u,"tom"]=(((K.shift(-1)<=1)|(N.shift(-1)<=3)).astype(float))*vs
    for u in("LTB","GLD"):
        px=I[u]; vs=(.10/ew(P[u])).clip(upper=2); S[u,"base"]=vs; S[u,"mom"]=(px>px.shift(252)*I["cash0"]/I["cash0"].shift(252)).astype(float)*vs; S[u,"sma"]=hyst(px,150,.01)*vs
    return pd.DataFrame(S).where(lambda z:z.notna(),0)
def unit_returns(S):
    """Excess return of each sleeve at 1x of the index with the next-open fill and its own trading cost."""
    X={}
    for (u,k) in S.columns:
        n,o=S[u,k].shift(1).fillna(0),S[u,k].shift(2).fillna(0); X[u,k]=o*(ON[u].fillna(0)-P["cash"])+n*ID[u].fillna(0)-(n-o).abs()*FEE/2
    return pd.DataFrame(X)
def kelly(X,frac,shrink,cap=3.):
    """Long-only weights maximising frac-Kelly growth with the mean shrunk toward zero and ridge on the variance."""
    m=X.mean().to_numpy()*252*shrink; C=np.cov(X.to_numpy().T)*252; C=C+np.eye(len(m))*np.trace(C)/len(m)*.10
    f=lambda w:-(m@w-.5/frac*w@C@w); g=lambda w:-(m-C@w/frac)
    return minimize(f,np.full(len(m),.05),jac=g,bounds=[(0,cap)]*len(m),method="L-BFGS-B").x
FUND={"NDX":"TQQQ","SOX":"SOXL","SPX":"UPRO","LTB":"TMF","GLD":"UGL"}
def to_funds(E,step=.15):
    """Exposure per index to fund weights: 1x and 3x funds (gold 2x), scaled down if more than 100% of capital is needed."""
    W={}
    capm={"GLD":2.}
    need=sum(E[u]/capm.get(u,3.) for u in E); s=1/need.clip(lower=1)
    for u in E: W[u]=snap(E[u]*s,step)
    return pd.DataFrame({FUND[u]:W[u]/capm.get(u,3.) for u in E})
def chain(S,X,first,frac=.5,shrink=.5,win=None,use=None,last=2026):
    cols=[c for c in S.columns if use is None or c in use]; E={u:pd.Series(0.,P.index) for u in dict.fromkeys(c[0] for c in cols)}; WW={}
    for y in range(first,last+1):
        tr=X.loc[(str(y-win) if win else "1990"):str(y-1),cols]; tr=tr.iloc[:-2]; w=kelly(tr,frac,shrink); WW[y]=dict(zip(cols,w.round(2)))
        for c,v in zip(cols,w):
            i=S.index[S.index.year==y]; E[c[0]].loc[i]+=S.loc[i,c]*v
    return E,WW
if __name__=="__main__":
    S=sleeves(); X=unit_returns(S); rows=[]
    print("unit sleeve Sharpe 90-99 / 00-12 / 13-26")
    for c in X: print(c, [round(X[c].loc[a:b].mean()/X[c].loc[a:b].std()*252**.5,2) for a,b in(("1990","1999"),("2000","2012"),("2013","2026"))],end="; ")
    print()
    for win in(None,10):
        for frac,sh in((.25,.5),(.5,.5),(1,.5)):
            E,WW=chain(S,X,2004,frac,sh,win); W=to_funds(E); r,t=run_open(W); n=f"stack w{win} f{frac} s{sh}"; z=st(r,"2004"); rows.append(("stack",n,"2004",z))
            print(n,z,years(r["2004":]).round(0).astype(int).tolist(),"gross",round(sum(E.values())["2004":].mean(),2),"to",round(t["2004":].mean()*252))
    for y in(2004,2012,2020,2026): print(y,{f"{k[0]}.{k[1]}":float(v) for k,v in WW[y].items() if v>.02})
    log(rows)
