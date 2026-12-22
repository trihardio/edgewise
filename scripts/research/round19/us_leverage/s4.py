"""Do the two short-term effects (dip buying at the next open, turn of month) exist in markets not used to find them? 1x, on minus off days."""
from sig import *
def stream(t):
    a=A[t].dropna(); o,h,l,c=[Y[k][t].reindex(a.index) for k in("Open","High","Low","Close")]; bad=(o==c).rolling(250).mean()>.3
    r=a.pct_change(); i=c/o-1; n=(1+r)/(1+i)-1; ibs=(c-l)/(h-l).where(h>l); r2=rsi(a,2)
    m=pd.Series(a.index.to_period("M"),a.index); g=m.groupby(m.values); N=g.cumcount()+1; K=g.transform("size")-N
    # hold from the next open to the open after: intraday of t+1 plus overnight into t+2
    f=(1+i.shift(-1))*(1+n.shift(-2))-1; f=f.where(~bad&(f.abs()<.3)&(o>0))
    return a,f,{"ibs.2":ibs<.2,"rsi20":r2<20,"ibs&rsi":(ibs<.2)&(r2<20),"ibs>.8":ibs>.8},r.where(r.abs()<.3),((K<=0)|(N<=3))
def t2(x,y): return (x.mean()-y.mean())/(x.var()/len(x)+y.var()/len(y))**.5
L=dict(us=["SPY","QQQ","IWM","DIA","XLK","SMH","XLU","XLP","XLE"],etf=["EFA","EEM","EWJ","EWG","EWT","EWY","EWZ"],other=["TLT","GLD","SLV","HYG","DBC","USO"],idx=["^N225","^GDAXI","^FTSE","^FCHI","^HSI","^BVSP","^BSESN","^KS11","^AXJO","^GSPTSE","^STI","^JKSE","^TWII","^MXX","^SSMI","^AEX","^IBEX"])
for g,ts in L.items():
    for t in ts:
        a,f,S,r,tom=stream(t); o=[]
        for k,s in S.items():
            for p,q in((None,"2012"),("2013",None)):
                w=f.loc[p:q].dropna(); on=s.reindex(w.index).fillna(False)
                o.append(f"{w[on].mean()*1e4:4.0f}/{w[~on].mean()*1e4:3.0f}({t2(w[on],w[~on]):4.1f})" if on.sum()>50 else "   -   ")
        w=r.dropna(); o.append("tom "+" ".join(f"{w[a_:b_][tom].mean()*1e4 if 0 else w.loc[a_:b_][tom.loc[a_:b_].reindex(w.loc[a_:b_].index)].mean()*1e4:3.0f}/{w.loc[a_:b_][~tom.reindex(w.loc[a_:b_].index)].mean()*1e4:2.0f}({t2(w.loc[a_:b_][tom.reindex(w.loc[a_:b_].index)],w.loc[a_:b_][~tom.reindex(w.loc[a_:b_].index)]):4.1f})" for a_,b_ in((None,"2012"),("2013",None))))
        print(t.ljust(8)," ".join(o))
