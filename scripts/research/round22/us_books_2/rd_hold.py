"""Report Day picks kept longer: from the report day's close to h sessions later, over IWM and over SPY; then the book with exits after 1, 2, 3, 5, 10 sessions (evening first, long, hedged with SPY short on the overnight part)."""
from us import *
import rd_all as A, fd
L,_=fd.load(); jj=L["j"].astype(int)[A.t.a.values]; ii=A.t.i.values; mc=A.t.mc.values; J,c=np.unique(jj,return_inverse=True); R=np.stack([np.nan_to_num(np.array(RX[:,q],"f4")) for q in J],1); C=np.vstack([np.zeros((1,len(J))),np.cumsum(np.log1p(np.maximum(R,-.99)),0)]); LS=np.r_[0,np.cumsum(np.log1p(SPY))]; tg=lambda h: np.exp(C[np.minimum(ii+1+h,T),c]-C[ii+1,c])-1; mk=lambda h,l: np.exp(l[np.minimum(ii+1+h,T)]-l[ii+1])-1
for zn,lo,hi in (("$500m-2bn",5e8,2e9),("$2-10bn",2e9,1e10),("$10bn+",1e10,1e15)):
    for s,cut in (("z",.95),("g",.95),("z",.9)):
        m=(A.SC[s]>cut)&(mc>=lo)&(mc<hi)&(yr[ii]>=2014)&(ii<T-22); out=[]
        for h in (1,2,3,5,10,21): x=(tg(h)-mk(h,LI))[m]; x=np.clip(x,-.6,.6); d=pd.Series(x).groupby(mon[ii[m]]).mean(); out.append(f"{h}: {100*x.mean():+.2f} (t {d.mean()/d.std()*len(d)**.5:+.1f})")
        print(zn,s,cut,"n",m.sum(),"after the close, over IWM |"," ".join(out),flush=True)
