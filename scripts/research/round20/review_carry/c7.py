import sys; sys.path.insert(0, "scripts/research/round20/review_carry")
import cc, numpy as np, pandas as pd, itertools
D={}; rows=[]
for N in (7,14):
    pre=cc.prep(N)
    for sl,ho,le,sw in itertools.product((10,20),(10,20,40),(0.,.5),(False,True)):
        T=[]; cc.run(pre,sl,ho,le,sw,trades=T)
        for h in T:
            if h["why"]=="dead":
                k=(cc.C[h["c"]],h["s"],h["p"],cc.IDX[h["out"]].date()); D[k]=D.get(k,0)+1
t=pd.DataFrame([(*k,v) for k,v in D.items()],columns=["coin","s","p","d","n"]).sort_values("d")
def back(r):
    i=cc.IDX.get_loc(pd.Timestamp(r.d,tz="UTC")); c=cc.C.index(r.coin); z={}
    a=cc.S[r.s]["o"][i:,c]; b=cc.P[r.p]["o"][i:,c]; 
    return ("spot gap %s"%(int(np.argmax(a>0)) if (a>0).any() else "end") if not a[0]>0 else "")+(" perp gap %s"%(int(np.argmax(b>0)) if (b>0).any() else "end") if not b[0]>0 else "")
t["what"]=t.apply(back,axis=1); t.to_pickle("scripts/research/round20/review_carry/data/dead.pkl"); print(len(t)); print(t.to_string(index=False,header=False))
