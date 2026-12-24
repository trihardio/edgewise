"""Engine A at fixed size 3 (what the rolling choice held every year since 2009): weekday of the check, five weekday tranches, and the fund-flow clock as a third equal-risk part."""
from eng_clock import *
sys.dont_write_bytecode=True; RR=ME.parents[1]; sys.path.insert(0,str(RR/"round19/us_leverage"))
import engine as E; from ens import P, ibs, MAP
U=E.U; r=P[U]; cash_=P["cash"]; I_=pd.DataFrame({u:ibs(MAP[u][0]) for u in E.EQ})
def rot(off):
    px,c=(1+r.fillna(0)).cumprod(),(1+cash_.fillna(0)).cumprod(); ready=r.notna().rolling(260).min().fillna(0)>0; wk=pd.Series(r.index.to_period("W"),r.index); first=(wk.groupby(wk).cumcount()==off)|((wk.groupby(wk).cumcount(ascending=False)==0)&(wk.groupby(wk).transform("size")<=off)); tot=0
    for L in E.LOOK:
        m=(sum((px/px.shift(n)).div(c/c.shift(n),axis=0)-1 for n in L)/len(L)).where(ready,-1)
        for s in E.SETS:
            for k in(1,2,9): e=((m[s].rank(axis=1,ascending=False)<=k)&(m[s]>0))/E.ewvol(r[s],60); e=e.reindex(columns=U).fillna(0.).where(first,np.nan).ffill().fillna(0.); tot=tot+e.mul((.2/E.bookvol(e,r)).fillna(0),axis=0)
    return tot/36
def held(x,size=3.,volcap=.6,step=.2):
    e=x*size; e=e.mul((volcap/E.bookvol(e,r)).clip(upper=1).fillna(0),axis=0); e=e.div((e/E.LEV).sum(axis=1).clip(lower=1),axis=0); o=e.copy()
    for u in U:
        cur=0.; v=e[u].to_numpy(); q=np.empty(len(v))
        for i,x_ in enumerate(v):
            if abs(x_-cur)>=step or (x_==0 and cur!=0): cur=x_
            q[i]=cur
        o[u]=q/E.LEV[u]
    w=o.rename(columns=E.FUND)[cols].reindex(pd.to_datetime(d)).fillna(0).values; return runo(w)[0]
eqr=lambda x:E.equal_risk(x,r,cash_)
if __name__=="__main__":
    R_=[eqr(rot(o)) for o in range(5)]; dp=eqr(E.dips(r,I_)); H=[held((x+dp)/2) for x in R_]; b=H[0]; rows=[]
    for o,h in enumerate(H): s,k=ln(f"check on session {o+1} of the week",h,b); rows.append(["engine weekday",o+1,s["cagr"],s["sh"],""])
    T5=held((sum(R_)/5+dp)/2); ln("five weekday tranches",T5,b); ln("mean of the five single days (five accounts)",np.mean(H,0),b)
    fl=pd.read_parquet(D/"flows.parquet"); ck=pd.DataFrame(0.,r.index,U); n=0
    for g in ("index","ndx","spx"):
        for sp in (5,10,20,40):
            x=pd.Series(zs(fl[g].values,sp),fl.index).reindex(r.index); 
            for k in (.25,.5,1): e=pd.Series(np.select([x<-k,x>k],[1.5,.0],.6),r.index).where(x.notna(),0); ck["NDX"]+=e/36*.5; ck["SPX"]+=e/36*.5
    ck=ck.mul((.2/E.ewvol(r[["NDX","SPX"]].mean(axis=1),32)).clip(upper=2),axis=0).fillna(0); C=eqr(ck); al=ck*0; al["NDX"]=al["SPX"]=.5; al=al.mul((.2/E.ewvol(r[["NDX","SPX"]].mean(axis=1),32)).clip(upper=2),axis=0).fillna(0); AL=eqr(al)
    ro=sum(R_)/5
    for nm,x in {"clock alone, size 3":C,"third part: clock":(ro+dp+C)/3,"third part: stocks always held (control)":(ro+dp+AL)/3,"quarter clock":(ro+dp)*.375+C*.25}.items(): s,k=ln(nm,held(x),T5); rows.append(["engine mix",nm,s["cagr"],s["sh"],f"v tranches {k[1]:.1f} t {k[2]:.1f}"])
    np.savez(D/"eng_mix.npz",T5=T5,b=b,ck=held((ro+dp+C)/3)); y=lambda r:[round(100*(np.prod(1+r[yr==u])-1)) for u in range(2004,2027)]; print("five tranches 2004-26",y(T5)); print("first session     ",y(b)); m4=yr>=2004; print("2004 on: tranches",{k:round(v,2) for k,v in st(T5,m4).items()},"single",[{k:round(v,2) for k,v in st(h,m4).items()} for h in H][:5])
    import csv; csv.writer(open(ME/"trials.csv","a",newline="",encoding="utf-8")).writerows(rows)
