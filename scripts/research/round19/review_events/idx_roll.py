"""Own rolling choice, matched-twin luck check and a rolling choice of the disclosure class itself."""
from idx import *
m=load(); a=feed(); S=sigS(m,a); score=lambda r: r.mean()/r.std() if r.std()>0 else -9
# P: 36 versions; H: 6; slots: 3
RP={}
for ma,tr,h,g in itertools.product((0,.05),(.15,.25,9),(60,90,120),(False,True)):
    s=sigP(m,a,ma=ma,gate=g); RP[ma,tr,h,g]=(s,tr,h)
RH={(y,b):sigH(m,y,b) for y in (.05,.08,.1) for b in (60,45)}
one={k:book(m,s,trail=t,hold={"P":h,"S":60,"H":60})[0] for k,(s,t,h) in RP.items()}; oh={k:book(m,s)[0] for k,s in RH.items()}
def chain(mult=1.,verbose=True):
    ch=[]
    for y in range(2024,2028):
        p=max(one,key=lambda k:score(one[k]["2023-07":str(y-1)])); q=max(oh,key=lambda k:score(oh[k]["2022":str(y-1)])); s,t,h=RP[p]
        B={n:book(m,s+S+RH[q],slots=n,trail=t,hold={"P":h,"S":60,"H":60},mult=mult)[0] for n in (10,20,30)}; n=max(B,key=lambda n:score(B[n]["2023-07":str(y-1)]))
        if verbose: print(y,"P(ma,trail,hold,gate)",p,"H",q,"slots",n)
        if y<2027: ch.append(B[n][str(y)])
    return pd.concat(ch)
c=chain(); print("ROLL",st(c),yr(c),"without 2025",st(c[c.index.year!=2025])["cagr"]); c.rename("ret").rename_axis("date").to_csv(D/"idx_roll.csv")
x=chain(2.,False); print("2x cost",st(x),yr(x)); v=[st(r["2024":]) for r in one.values()]; print("all 36 P versions 2024+: positive",sum(z["cagr"]>0 for z in v),"median cagr",np.median([z["cagr"] for z in v]),"range",min(z["cagr"] for z in v),max(z["cagr"] for z in v),"median 2026",np.median([yr(r)[2026] for r in one.values()]))
# twins: same dates, other stocks passing the same trend and value filter with similar turnover
P=sigP(m,a); rng=np.random.default_rng(3); cols=m["close"].columns; el=(m["adj"]>1.05*m["ma100"]).values&(m["v20"]>=1e9).values; V=m["v20"].values; Z=[]
for _ in range(100):
    s=[]
    for i,c,k,ex in P:
        j=cols.get_loc(c); w=np.where(el[i-1]&(V[i-1]>V[i-1,j]/3)&(V[i-1]<V[i-1,j]*3))[0]; w=w[w!=j]; 
        if len(w): s.append((i,cols[rng.choice(w)],"P",ex))
    Z.append(st(book(m,s)[0]["2024":])["cagr"])
print("P alone",st(book(m,P)[0]["2024":])["cagr"],"twins median %.1f 95th %.1f best %.1f"%(np.median(Z),np.percentile(Z,95),max(Z)))
# disclosure classes: same rule on every common title, class chosen each year on the past only
a["k"]=a.title.str.lower().str.replace(r"[^a-z ]"," ",regex=True).str.split().str[:5].str.join(" "); n=a.k.value_counts(); K=n[n>=150].index; out={}
for k in K:
    q=a[a.k==k]; s=sigP(m,q,pat="")
    if len(s)>=30: out[k]=book(m,s)[0]
out["PLAN"]=book(m,P)[0]; rk=pd.Series({k:st(r["2024":])["cagr"] for k,r in out.items()}).sort_values(ascending=False); print(len(out),"classes; 2024+ cagr top 6:",rk.head(6).to_dict(),"median",rk.median())
ch=[]
for y in range(2024,2027):
    g=sorted(out,key=lambda k:-score(out[k]["2023-07":str(y-1)])); print(y,"class pick",g[0],"| PLAN rank on the past",g.index("PLAN")+1); ch.append(out[g[0]][str(y)])
c=pd.concat(ch); print("rolling class pick",st(c),yr(c))
