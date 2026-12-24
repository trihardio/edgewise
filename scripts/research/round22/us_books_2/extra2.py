"""(1) fresh Filing Drift: sell after 5 or 10 sessions when the pick trails IWM; (2) Report Day by the size of the overnight gap; (3) are the companies without an opening price (mostly dead ones) different on the report day?"""
from us import *
import fd; from hedge import hedge
L,_=fd.load(); own=np.nan_to_num(np.load(D/"rel_age.npy"),nan=-1); B=fd.book(L); j=L["j"].astype(int); i=np.maximum(L["i"],0); g=L["g"]; hs=L["hs"]; mc=L["mc"]; rows=[]
M0,I0=fd.grid(B,L,own<3); C=pick(M0); C5=pick(M0,first=2015); r0,v0=chain(M0,C,I0); h0=hedge(*chain(M0,C5,I0))[0]; show("fresh",r0); show("     hedged",h0)
cr=np.vstack([np.zeros((1,len(B.J)),"f4"),np.cumsum(np.log1p(np.maximum(B.R,-.99)),0,dtype="f8").astype("f4")]); e0=np.where(np.isfinite(L["eo"]),1/L["eo"],1.)
for d in (3,5,10):
    e=np.minimum(i+d-1,T-1); rel_=e0*np.exp(cr[e+1,B.c]-cr[i+1,B.c])-np.exp(LI[e+1]-LI[i+1])          # known at the close of session d; sold at the close of the next session
    for lim in (0.,-.05,-.1):
        cut=rel_<lim; M,I=np.zeros_like(M0),np.zeros_like(I0)
        for q,(b,c,H,n) in enumerate(VER):
            lo,hi=BANDS[b]; k=np.flatnonzero(L["ok"]&(own<3)&(mc>=lo)&(mc<hi)&(g>c)); x=np.minimum(np.where(cut&(H>d),i+d,i+H),T+50); M[q],I[q]=B.run(k,H,n,x=x)
        r,v=chain(M,C,I); h=hedge(*chain(M,C5,I))[0]; s=show(f"out after {d} sessions when under {100*lim:+.0f}% v IWM",r); print("     ",dl(r,r0),"invested",v[yr>=2016].mean().round(2)); s2=show("     hedged",h); print("     ",dl(h,h0),flush=True); rows+=[["exit laggards",f"{d} {lim}",s["cagr"],s["sh"],""],["exit laggards",f"{d} {lim} hedged",s2["cagr"],s2["sh"],""]]
trial(rows)
print("(2) first day by gap; opening to close, spread under 0.5%, fresh, $300m+")
op=np.isfinite(L["eo"]); r1=np.where(op,1/L["eo"]-1,np.nan); r1=np.where((r1>-.8)&(r1<2),r1,np.nan); cc=np.array([RX[a,b] for a,b in zip(i,j)],"f8"); gap=(1+cc)*L["eo"]-1; m=(own<3)&L["ok"]&(hs<.005)&(yr[i]>=2014)
def ln(nm,k,x): x=x[k]; f=np.isfinite(x); x=x[f]; q=pd.Series(x).groupby(i[k][f]).mean(); print(f"{nm:46s} n {len(x):5d} mean {100*x.mean():+.2f} med {100*np.median(x):+.2f} up {100*(x>0).mean():.0f}% t {q.mean()/q.std()*len(q)**.5:+.1f} net {100*(x-2*(hs[k][f]+.0005)).mean():+.2f} from 2022 {100*x[yr[i[k][f]]>=2022].mean():+.2f}")
for tag,s,sg in (("best 5%",g>.95,1),("worst 5%",g<.05,-1),("middle",(g>.4)&(g<.6),1)):
    for a,b in ((-1,-.05),(-.05,-.02),(-.02,.0),(.0,.02),(.02,.05),(.05,.1),(.1,2)): ln(f"{tag} gap {100*a:+.0f} to {100*b:+.0f}%",m&(mc>=3e8)&s&(gap>a)&(gap<=b),sg*r1)
print("(3) close to close on the report day: with and without an opening price")
for tag,s in (("best 5%",g>.95),("worst 5%",g<.05)):
    for z,a,b in (("50-300",5e7,3e8),("300+",3e8,1e14)): [ln(f"{tag} {z} {'with' if o else 'without'} opening",m&s&(mc>=a)&(mc<b)&(op==bool(o)),np.where(np.abs(cc)<2,cc,np.nan)) for o in (1,0)]
