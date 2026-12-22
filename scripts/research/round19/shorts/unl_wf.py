"""Walk-forward of the unlock jump short: threshold x horizon x min age x hedge, chosen each year on earlier years' Sharpe."""
import itertools
from infl2 import *; from hedges import series
H=series()
def wf(res,y0=2022,top=1,verbose=True,start="2020-10-01"):
    out=[];pk=[]
    for Y in range(y0,2027):
        sc={g:(lambda v:v.mean()/v.std() if v.std()>0 else -9)(x[start:f"{Y-1}-12-31"]) for g,x in res.items()}
        best=sorted(sc,key=lambda g:-sc[g])[:top]; pk.append((Y,best[0])); out.append(sum(res[g][str(Y)].astype(float) for g in best)/top)
    return pd.concat(out),pk
if __name__=="__main__":
    for nm,mk in (("all schedules",True),("adapter already public",kn)):
        R1={};R2={}
        for N,thr,ma,hd in itertools.product((14,21,30,45,60),(.1,.15,.2,.3),(30,60),("alt","btc")):
            f=fac(N); 
            for k,RR in ((1,R1),(2,R2)): RR[(N,thr,ma,hd)]=bk(f,thr,k,mask=mk,minage=ma,hd=H[hd].reindex(L.o.index).fillna(0))[0]
        a=pd.Series({g:stat(x,"2021-01-01")["sr"] for g,x in R1.items()}); print(nm,len(a),"SR median %.2f min %.2f max %.2f share>0 %.2f"%(a.median(),a.min(),a.max(),(a>0).mean()))
        for top in (1,5,10):
            x,pk=wf(R1,top=top); s=stat(x); print(" top",top,{k:round(v,2) for k,v in s.items()},years(x)); 
            if top==1: print("   ",pk)
        # 2x costs with the same picks
        z=[]
        for Y in range(2022,2027):
            g=max(R1,key=lambda g:(lambda v:v.mean()/v.std() if v.std()>0 else -9)(R1[g]["2020-10-01":f"{Y-1}-12-31"])); z.append(R2[g][str(Y)])
        print("  2x",{k:round(v,2) for k,v in stat(pd.concat(z)).items()})
        pd.to_pickle(R1,HERE/f"out/unl_wf_{'all' if mk is True else 'known'}.pkl")
