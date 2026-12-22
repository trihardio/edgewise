"""Walk-forward ridge: predict the next open-to-open return in units of its volatility from causal features; leverage = k * forecast / volatility."""
from stack import *
def feats(u):
    px=I[u]; r=P[u]; v=ew(r)/252**.5; x,z=P["VIX"],P["VIX3M"]; d=lambda n:(px.pct_change(n)/v/n**.5).clip(-4,4)
    b=ibs(MAP[u][0]); g=signals(u); hv=r.rolling(20).std()*252**.5
    f={"ibs":b-.5,"ibslo":(b<.2)*1.,"r1":d(1),"r2":d(2),"r5":d(5),"r10":d(10),"r21":d(21),"r63":d(63),"r252":d(252),"sma":g["sma200"]-.5,"un":g["un_or_sma"]-.5,"rsi2":rsi(px,2)/100-.5,
       "ibslo_up":(b<.2)*(g["sma200"]-.5),"dd":(px/px.rolling(252).max()-1).clip(-.5,0)*5,"vr":np.log(hv/(r.rolling(120).std()*252**.5)),"lvol":np.log(hv/.2),
       "vrp":((x-hv*100)/10).clip(-2,2),"vix10":np.log(x/x.rolling(10).mean())*5,"vix63":np.log(x/x.rolling(63).mean())*2,"ts":(x/z-.9)*5,
       "rate20":D10.diff(20),"rate120":D10.diff(120),"baa20":BA.diff(20)*2,"bondm":g["bond_up"]-.5,"tom":(((K.shift(-1)<=1)|(N.shift(-1)<=3))*1.-.25),"win":g["winter"]-.5}
    return pd.DataFrame(f).fillna(0).clip(-5,5)
def target(u):
    f=(1+ID[u].shift(-1))*(1+ON[u].shift(-2))-1-P["cash"]; return f/(ew(P[u])/252**.5)
def walk(us,first=2004,lam=3000,win=None,start="1990",cols=None):
    Fe={u:feats(u) for u in us}; T={u:target(u).clip(-5,5) for u in us}; out={u:pd.Series(0.,P.index) for u in us}; co={}
    for y in range(first,2027):
        A_,B_=[],[]
        for u in us:
            f=Fe[u].loc[(str(y-win) if win else start):str(y-1)].iloc[:-3]; ok=P["VIX"].reindex(f.index).notna(); f=f[ok]; f=f if cols is None else f[cols]; A_.append(f); B_.append(T[u].reindex(f.index).fillna(0))
        Z=pd.concat(A_); q=pd.concat(B_).to_numpy(); s=Z.std().replace(0,1); m=Z.mean(); M=((Z-m)/s).to_numpy(); n=len(us)
        w=np.linalg.solve(M.T@M+lam*n*np.eye(M.shape[1]),M.T@(q-q.mean())); co[y]=pd.Series(w,Z.columns)
        for u in us:
            f=Fe[u].loc[str(y)]; f=f if cols is None else f[cols]; out[u].loc[str(y)]=((f-m)/s).to_numpy()@w+q.mean()*.7
    return out,co
if __name__=="__main__":
    rows=[]
    for us in(("NDX",),("SPX",),("SOX",),("NDX","SPX","SOX")):
        for lam in(1000,5000,20000):
            pr,co=walk(us,lam=lam)
            for u in us:
                p_=pr[u]; t=target(u); a=pd.concat([p_,t],axis=1).loc["2004":].dropna(); ic=[round(a.loc[i:j].corr().iloc[0,1],3) for i,j in(("2004","2012"),("2013","2018"),("2019","2026"))]
                L=(p_*252**.5/(ew(P[u]))*.5*252**.5/252**.5).clip(0,3); L=(p_*252/ (ew(P[u])*252**.5)*.5).clip(0,3)
                W=pd.DataFrame({FUND[u]:snap(L,.3)/3}); r,to=run_open(W); z=st(r,"2004"); n=f"ridge {'+'.join(us)}>{u} l{lam} halfK"; rows.append(("ml",n,"2004",z)); print(n.ljust(40),"IC",ic,z,"L",round(L["2004":].mean(),2),"to",round(to["2004":].mean()*252))
    print(co[2026].sort_values().round(3).to_dict()); print({u:st(P[u],"2004") for u in("NDX","SPX","SOX")}); log(rows)
