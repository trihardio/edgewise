"""Diagnostics of the two 'six' books: years, biggest trades, without the best names/days, random books with the same gate and look."""
from book import *
m=load(); f=feats(m); P=prep(m); S,E="2005-01-01","2020-01-01"; idx=P["idx"]; syms=m["C"].columns
six=["mom63","smooth","hi52","volshock","resmom","dy"]; g=m["bull"].to_numpy()
# equal-weight tier, rebalanced each 20 sessions, costs on turnover, trades one session late
def ew(U,gate=None):
    r=m["ret"].fillna(0).to_numpy(float); u=U.to_numpy(); tk=P["tick"]; a,b=idx.searchsorted(pd.Timestamp(S)),idx.searchsorted(pd.Timestamp(E)); w=np.zeros(u.shape[1]); out=[]; tgt=None
    for t in range(a,b):
        w=w*(1+r[t]); pr=w.sum()+(1-wsum if t>a else 1); out.append(pr-1); w=w/pr
        if tgt is not None:
            dw=tgt-w; c=(np.where(dw>0,dw*(BUY_FEE),-dw*SELL_FEE)+abs(dw)*np.nan_to_num(tk[t],nan=.01)).sum(); out[-1]=(1+out[-1])*(1-c)-1; w=tgt.copy(); tgt=None
        wsum=w.sum()
        gg=gate is None or gate[t]
        if t%20==0 or (gate is not None and gate[t]!=gate[t-1]): tgt=(u[t]/max(u[t].sum(),1) if gg else np.zeros_like(w)).astype(float)
    return (1+pd.Series(out,idx[a:b])).cumprod()
U1,U2=m["liq"],m["liq"]|m["mid"]
B={"EW liq":ew(U1),"EW liq bull":ew(U1,g),"EW 1bn":ew(U2),"EW 1bn bull":ew(U2,g),"IHSG":m["X"][(idx>=S)&(idx<E)]}
for n,e in B.items(): o=odd(e.index); print(n.ljust(14),*[ {k:round(float(v),2) for k,v in stats(e,None,s).items()} for s in (o,~o,None)])
pd.DataFrame(B).to_parquet("cache/bench.parquet")
Y=pd.DataFrame({n:100*(e.groupby(e.index.year).last()/e.groupby(e.index.year).last().shift(1).fillna(e.iloc[0])-1) for n,e in B.items() if n!="EW 1bn"})
for un,U in (("liq",U1),("1bn",U2)):
    e,T=run(P,zmix(f,six,U),g,S,E,N=10,keep=25); Y[un+" six"]=100*(e.groupby(e.index.year).last()/e.groupby(e.index.year).last().shift(1).fillna(1e8)-1)
    T["sym"]=syms[T.j]; print(un,"top trades"); print(T.nlargest(8,"pct")[["in","out","sym","pct","days","w"]].to_string(index=False)); 
    r=e.pct_change().fillna(0); rr=r.copy(); rr[r.nlargest(10).index]=0; print("CAGR",stats(e)["cagr"],"without best 10 days",stats((1+rr).cumprod())["cagr"],"sum pct*w by sym top5 share",(T.pct*T.w).groupby(T.sym).sum().nlargest(5).round(1).to_dict(),"total",(T.pct*T.w).sum().round(1))
    print(T.groupby("why").pct.agg(["size","mean"]).round(1).T.to_string())
print(Y.round(0).to_string())
