"""Three more ideas on fresh Filing Drift picks: (a) busy filing days, Fridays; (b) what the first day tells: drop losers, hold winners longer; (c) news of the same industry on the same evening is not tested here. Event level first, then the book for whatever survives."""
from us import *
import fd
L,_=fd.load(); own=np.nan_to_num(np.load(D/"rel_age.npy"),nan=-1); j=L["j"].astype(int); i=L["i"]; g=L["g"]; B=fd.book(L); mc=L["mc"]
base=L["ok"]&(own<3)&(mc>=5e7)&(mc<2e9)&(g>.97)&(i>0)&(i<T-43)&(yr[np.maximum(i,0)]>=2014); k=np.flatnonzero(base); print("fresh picks",len(k))
C=np.vstack([np.zeros((1,len(B.J)),"f4"),np.cumsum(np.log1p(np.maximum(B.R,-.99)),0,dtype="f8").astype("f4")])
def leg(k,a,b): s=B.c[k]; u=i[k]+1; return np.exp(C[u+b,s]-C[u+a,s])-np.exp(LI[u+b]-LI[u+a])   # from the close a sessions after the buying day to the close b sessions after it, over IWM
eo=np.where(np.isfinite(L["eo"][k]),1/L["eo"][k]-1,np.nan); d1=eo-IWM[i[k]]; f21=leg(k,0,20); f42=leg(k,20,41)
def tm(x,d): m=pd.Series(x).groupby(mon[d]).mean(); return m.mean()/m.std()*len(m)**.5
def line(nm,m,x): m=m&np.isfinite(x); print(f"{nm:52s} n {m.sum():5d} mean {100*x[m].mean():+.2f} med {100*np.median(x[m]):+.2f} up {100*(x[m]>0).mean():.0f}% t {tm(x[m],i[k][m]):+.1f}  from 2020 {100*x[m&(yr[i[k]]>=2020)].mean():+.2f}")
full=B.fwd(21)[k]
cnt=np.bincount(i[(i>0)],minlength=T)[i[k]]; q=pd.qcut(cnt,4,labels=False); print("(a) reports fillable on the same day; 21 sessions over IWM")
for a in range(4): line(f"busy quarter {a} ({cnt[q==a].min()} to {cnt[q==a].max()} reports)",q==a,full)
wd=(days[i[k]].astype(int)+3)%7
for a in range(5): line("bought on "+"Mon Tue Wed Thu Fri".split()[a],wd==a,full)
print("(b) return of the first day (opening to close, over IWM), then sessions 2 to 21 and 22 to 42")
b=pd.qcut(d1,5,labels=False)
for a in range(5): line(f"first day fifth {a} (mean {100*np.nanmean(d1[b==a]):+.1f}%): next 20",b==a,f21)
for a in range(5): line(f"first day fifth {a}: sessions 22-42",b==a,f42)
r5=leg(k,0,4)+np.nan_to_num(d1); b5=pd.qcut(r5,5,labels=False); f=leg(k,4,20)
for a in range(5): line(f"first five days fifth {a} (mean {100*r5[b5==a].mean():+.1f}%): next 16",b5==a,f)
r21=np.nan_to_num(d1)+f21; b2=pd.qcut(r21,5,labels=False)
for a in range(5): line(f"first 21 sessions fifth {a} (mean {100*r21[b2==a].mean():+.1f}%): next 21",b2==a,f42)
