"""The IWM hedge of Filing Drift at its measured borrow cost, and cheaper ways to hold the same short."""
from us import *
t=pd.read_csv(D/"borrow.csv",index_col=0); g=(t[["RWM","TWM","SRTY"]].mean(1)-t[["SH","SDS","SPXU"]].mean(1))
# broker's fee: the banks' Russell-minus-S&P spread of the year, lifted so that 2026 equals IBKR's fee of 23 December 2026 (1.11%)
FEE_Y=(g+1.11-g[2026]).clip(lower=.5)/100; FEE=np.array([FEE_Y.get(y,FEE_Y.mean()) for y in yr]); SWAP=np.array([g.get(y,g.mean()) for y in yr])/100
def weights(idx=IWM,ref=SPY):
    cs=lambda r:np.cumsum(np.log1p(r)); q=cs(idx)-cs(ref); lv=np.exp(cs(idx)); ma=pd.Series(lv).rolling(200).mean().values; sig=[np.ones(T,bool)]+[np.r_[np.zeros(w,bool),q[w:]<q[:-w]] for w in (21,63,126)]+[lv<ma]; return [np.r_[0,(h*s)[:-1]] for h,s in [(0,np.ones(T))]+[(h,s) for h in (.5,1.) for s in sig]]
HN=["never"]+[f"{h} {s}" for h in ("50%","100%") for s in ("always","trail21","trail63","trail126","<200d")]
def hedge(r,inv,fee=FEE,trade=.0005,credit=0.,idx=IWM,only=None,y0=2015,W=None):
    """short against the invested share of the evening before; credit = share of the bill paid on the short's proceeds (1 for a futures short). Returns chain, choice, all versions"""
    iv=np.r_[0,inv[:-1]]; B=[]
    for w in (W or weights(idx)): h=w*iv; dr=np.r_[0,h[:-1]*(1+idx[:-1])]; B.append(r-h*idx-np.abs(h-dr)*trade-h*fee/252+h*credit*TB)
    B=np.array(B)
    if only is not None: return B[only],None,B
    o=r.copy(); C={}
    for Y in range(2016,2027): m=(yr>=y0)&(yr<Y); C[Y]=int(np.argmax(B[:,m].mean(1)/B[:,m].std(1))); o[yr==Y]=B[C[Y],yr==Y]
    return o,C,B
def full(M,I):
    """chain that also has 2015 (from 2014's best five) so that the hedge can be chosen from January 2016 on"""
    C=pick(M,first=2015); return chain(M,C,I)
if __name__=="__main__":
    print("fee a year by year %",{int(y):round(100*v,2) for y,v in FEE_Y.items()},"mean from 2016",round(100*FEE_Y[2016:].mean(),2)); s=np.load(D/"fd_base.npz"); r,v=full(s["M"],s["I"]); show("plain",r); rows=[]
    b,C,B0=hedge(r,v,fee=.003); show("IWM short, 0.3% borrow (as on paper)",b)
    for nm,kw in {"measured borrow":{}, "measured borrow x2":dict(fee=2*FEE),"borrow 5%":dict(fee=.05),"futures short (bill earned, banks' spread)":dict(fee=SWAP,credit=1.,trade=.0002)}.items():
        h,C,B=hedge(r,v,**kw); q=show(nm,h); print("     v paper form:",dl(h,b),"choice",{Y:HN[c] for Y,c in C.items() if Y in(2016,2020,2026)}); rows.append(["hedge",nm,q["cagr"],q["sh"],""])
    h,C,B=hedge(r,v); [show("   measured, "+HN[k],B[k]) for k in range(1,11)]; print("invested",v[yr>=2016].mean())
    from hedge_alt import alt; alt(r,v,h)
    trial(rows)
