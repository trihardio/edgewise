"""Dual momentum and trend risk parity in leveraged funds; portfolio volatility target. Then a yearly rolling pick of the version."""
from stack import *
U=["NDX","SOX","SPX","LTB","GLD"]; CAPM=pd.Series({"NDX":3.,"SOX":3.,"SPX":3.,"LTB":3.,"GLD":2.})
RU=P[U]; IU=I[U]
def pvol(E,tv,span=32):
    """Scale exposures so the book's own recent volatility (current holdings, past returns) meets tv."""
    r=RU.loc[E.index].fillna(0).to_numpy(); e=E.to_numpy(); C=np.zeros((len(E.columns),)*2); a=2/(span+1); o=np.zeros(len(e))
    for i in range(len(e)):
        C=(1-a)*C+a*np.outer(r[i],r[i]); o[i]=(e[i]@C@e[i]*252)**.5
    k=(tv/pd.Series(o,E.index).replace(0,np.nan)).fillna(0); return E.mul(k,axis=0)
def book(E,tv,step=.15,capsum=1.):
    E=pvol(E,tv); need=(E/CAPM).sum(axis=1); E=E.div((need/capsum).clip(lower=1),axis=0)
    W=pd.DataFrame({FUND[u]:snap(E[u],step)/CAPM[u] for u in U}); return W
def mom(lbs): return sum((IU/IU.shift(n)).div(I["cash0"]/I["cash0"].shift(n),axis=0)-1 for n in lbs)/len(lbs)
def rolling_pick(R_,first,score,win=None):
    o=[]; pick={}
    for y in range(first,2027):
        tr=R_.loc[(str(y-win) if win else "1990"):str(y-1)]; b=max(R_.columns,key=lambda c:score(tr[c])); pick[y]=b; o.append(R_[b].loc[str(y)])
    return pd.concat(o),pick
def s_sh(x): return x.mean()/x.std()
def s_gr(ddmax):
    def f(x):
        e=(1+x).cumprod(); d=(1-e/e.cummax()).max(); return np.log1p(x).mean() if d<=ddmax else -d
    return f
if __name__=="__main__":
    out={}; rows=[]; iv=1/pd.DataFrame({u:ew(P[u],60) for u in U})
    ok=P[U].notna().rolling(260).min().fillna(0)
    for ln,lb in{"12":[252],"1-12":[21,63,126,252],"3-6":[63,126],"6-12":[126,252]}.items():
        m=mom(lb).where(ok>0,-1)
        for un,us in{"all":U,"eq+gld":["NDX","SOX","SPX","GLD"],"ndx,ltb,gld":["NDX","LTB","GLD"]}.items():
            mm=m[us]
            for k in(1,2,9):
                g=(mm.rank(axis=1,ascending=False)<=k)&(mm>0); E=(g*iv[us]).reindex(columns=U).fillna(0).astype(float)
                wk=pd.Series(P.index.weekday,P.index); 
                E=E.where(pd.Series(P.index.to_period("W"),P.index).ne(pd.Series(P.index.to_period("W"),P.index).shift(1)),np.nan).ffill().fillna(0)
                for tv in(.25,.4):
                    r,t=run_open(book(E,tv)); n=f"dm {ln} {un} k{k} tv{tv}"; out[n]=r; z=st(r,"2004"); rows.append(("s5",n,"2004",z)); z["to"]=round(t["2004":].mean()*252); z["18+"]=st(r,"2018")["sh"]; z["90-03"]=st(r,"1990","2003")["sh"]
                    if tv==.4: print(n.ljust(30),list(z.values()))
    D_=pd.DataFrame(out); D_.astype("float32").to_parquet("data/s5.parquet"); log(rows)
    for nm,sc in(("sharpe",s_sh),("growth dd<50",s_gr(.5)),("growth dd<65",s_gr(.65))):
        r,p=rolling_pick(D_,2004,sc); print("ROLL",nm,st(r,"2004"),years(r).round(0).astype(int).tolist(),p[2004],p[2015],p[2026]); log([("s5roll",nm,"2004",st(r,"2004"))])
