"""Coverage of the release table by year, the untouched autumn of 2026, and random delays as a control for the freshness rule."""
from us import *
import fd
L,_=fd.load(); B=fd.book(L); own=np.nan_to_num(np.load(D/"rel_age.npy"),nan=-1); y=yr[np.maximum(L["i"],0)]; p=L["ok"]&(L["mc"]>=5e7)&(L["mc"]<2e9); F=B.fwd(21)
t=pd.DataFrame({u:[(p&(y==u)).sum()]+[round(100*(p&(y==u)&m).sum()/(p&(y==u)).sum()) for m in (own==-1,own==0,(own>=1)&(own<=2),own>=3)]+[round(100*(p&(y==u)&(L["g"]>.97)&(own>=3)).sum()/max((p&(y==u)&(L["g"]>.97)).sum(),1))] for u in range(2014,2027)},index=["reports","no release %","same evening %","1-2 sessions %","3+ sessions %","3+ among picks %"]); print(t.to_string())
s=np.flatnonzero(p&(L["g"]>.95)&(L["i"]>=sess("2026-10-01"))); e=np.minimum(L["i"]+21,T-1); LC=np.vstack([np.zeros((1,len(B.J))),np.cumsum(np.log1p(np.maximum(B.R,-.99)),0,dtype="f8")]); g0=np.where(np.isfinite(L["eo"]),1/L["eo"],1.); f=g0*np.exp(LC[e+1,B.c]-LC[L["i"]+1,B.c])-np.exp(LI[e+1]-LI[L["i"]+1])
for c in (.95,.97): q=s[L["g"][s]>c]; a,b=f[q[own[q]<3]],f[q[own[q]>=3]]; print(f"October to 21 December 2026, score over {c}, up to 21 sessions over IWM: fresh {len(a)} {100*a.mean():+.1f} (median {100*np.median(a):+.1f}), stale {len(b)} {100*b.mean():+.1f} (median {100*np.median(b):+.1f})")
# is it the age of the news or the kind of company? same companies, their fresh and stale reports
q=pd.DataFrame(dict(j=L["j"],st=own>=3,f=F))[p&(L["g"]>.97)&np.isfinite(F)&(y>=2014)]; k=q.groupby("j").st.transform("nunique")==2; w=q[k].groupby(["j","st"]).f.mean().unstack(); d=w[False]-w[True]; print("companies with both kinds of picks",len(w),f"fresh minus stale {100*d.mean():+.1f} t {d.mean()/d.std()*len(d)**.5:+.1f}")
hb=q.assign(late=L["g"][q.index])
X=np.c_[np.ones(len(q)),q.st,L["g"][q.index],np.log(L["mc"][q.index]),L["hs"][q.index],*[(y[q.index]==u)*1. for u in range(2015,2027)]]; b=np.linalg.lstsq(X,q.f.values,rcond=None)[0]; r=q.f.values-X@b; V=np.linalg.inv(X.T@X); V=V@((X*r[:,None]).T@(X*r[:,None]))@V; print(f"with score, size, spread and year equal: stale news costs {100*b[1]:+.1f} points in 21 sessions, t {b[1]/V[1,1]**.5:+.1f}")
