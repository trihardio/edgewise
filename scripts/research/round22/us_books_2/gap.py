"""A price limit on the opening order: buy only when the stock opens at most x above its last close (a limit-on-open order does this without knowing the price first). Fresh Filing Drift and Insider Scorecard."""
from us import *
import fd, ins; from hedge import hedge, full
XS=(9.,.15,.10,.07,.05,.03,.02,.01,.0); rows=[]
def gaps(j,i,eo): r=np.array([RX[a,b] for a,b in zip(np.maximum(i,0),j)],"f8"); return np.where(np.isfinite(eo),(1+r)*eo-1,np.nan)
def tab(F,g,p,tag):
    q=pd.cut(g[p],[-1,-.05,-.02,0,.02,.05,.1,9]); t=pd.DataFrame({"q":q,"F":F[p],"y":yr[I_[p]]}).dropna(); a=t.groupby("q").F.agg(["size","mean","median"]); print(tag,"from the open to H sessions later over IWM, by size of the opening gap:"); print("  "+" | ".join(f"{k}: n {int(v['size'])} {100*v['mean']:+.1f} med {100*v['median']:+.1f}" for k,v in a.iterrows()))
    e=t.groupby([t.q.map(lambda x:x.left>=.05),"y"],observed=True).F.mean().unstack(0); print("  gap over 5% better than under in",int((e[True]>e[False]).sum()),"of",len(e.dropna()),"years")
def rolling(ch,first=2016):
    """each January the limit with the best past Sharpe"""
    o=np.zeros(T); c={}
    for Y in range(first,2027): m=(yr>=2014)&(yr<Y); s={x:r[m].mean()/r[m].std() for x,r in ch.items()}; c[Y]=max(s,key=s.get); o[yr==Y]=ch[c[Y]][yr==Y]
    return o,c
L,_=fd.load(); own=np.nan_to_num(np.load(D/"rel_age.npy"),nan=-1); B=fd.book(L); I_=np.maximum(L["i"],0); g=gaps(L["j"].astype(int),L["i"],L["eo"]); fr=L["ok"]&(own<3); p=fr&(L["g"]>.97)&(L["mc"]>=5e7)&(L["mc"]<2e9)&(yr[I_]>=2014)&np.isfinite(g); tab(B.fwd(21),g,p,"FILING DRIFT fresh >.97, 21"); ch={}; hg={}
for x in XS: M,I=fd.grid(B,L,(own<3)&~(g>x)); r=chain(M,pick(M,first=2015)); ch[x]=r; hg[x]=hedge(*full(M,I))[0]; q=show(f"limit {x:+.0%}",r); print("      ",dl(r,ch[9.]),"| hedged",dl(hg[x],hg[9.])); rows.append(["gap limit",f"filing {x}",q["cagr"],q["sh"],""])
r,c=rolling(ch); show("limit chosen each January",r); print("      ",c,dl(r,ch[9.]))
x,Bi=ins.load(); I_=x.i.values; gi=gaps(x.j.values.astype(int),x.i.values,x.eo.values); p=x.ok.values&(np.nan_to_num(x.q5.values,nan=-1)>=.95)&np.isfinite(gi)&(yr[np.minimum(I_,T-1)]>=2013); I_=np.minimum(I_,T-1); tab(Bi.fwd(5),gi,p,"INSIDER >.95, 5"); ch={}
for u in XS: r,v=ins.book(x,Bi,keep=~(gi>u)); ch[u]=r; q=show(f"insider limit {u:+.0%}",r); print("      ",dl(r,ch[9.])); rows.append(["gap limit",f"insider {u}",q["cagr"],q["sh"],""])
r,c=rolling(ch); show("limit chosen each January",r); print("      ",c,dl(r,ch[9.])); trial(rows)
