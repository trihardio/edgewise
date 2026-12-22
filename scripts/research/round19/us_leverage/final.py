"""Final rolling chains, luck checks and return files. Engine = fund rotation (dm) + dip overlay (dip); Engine B adds a bitcoin trend sleeve."""
import uni
from uni import *
from stack import ew
from s5 import rolling_pick, s_gr, s_sh
import pickle, sys
PICK=s_gr(.50)   # January rule: highest past growth among versions whose past drawdown stayed within 50%
fam=pickle.load(open(HERE/"data/fam.pkl","rb")); fam={k:v.loc["1996-06":] for k,v in fam.items()}
MIX=[("dm",),("dip",),("tr",),("dm","dip"),("dip","tr"),("dm","ml"),("dm","dip","ml"),("dm","dip","ml","tr")]; SZ=[(1,.4),(1.5,.4),(2,.5),(3,.6),(4,.8)]
def setu(U,capm):
    for m in(stack,s5,ens): m.U=U; m.CAPM=pd.Series(capm); m.RU=P[U]; m.FUND=FUND
BASE=["NDX","SOX","SPX","LTB","GLD"]; C5={"NDX":3.,"SOX":3.,"SPX":3.,"LTB":3.,"GLD":2.}
def chainA(fm,first=2004,fee=FEE,sizes=SZ,mixes=MIX,score=PICK):
    setu(BASE,C5); W={}; o={}
    for c in mixes:
        E=sum(fm[k] for k in c)/len(c)
        for k,tv in sizes: n=f"{'+'.join(c)}|{k}|{tv}"; W[n]=ens.cap_book(E,k,tv); o[n]=run_open(W[n],fee)[0]
    C=pd.DataFrame(o).loc["1997":]; _,p=rolling_pick(C,first,score); w=pd.concat([W[p[first]].loc[:str(first-1)]]+[W[n].loc[str(y)] for y,n in p.items()]); return w,run_open(w,fee)[0],p
def chainB(fee=FEE):
    b=A["BTC-USD"].dropna().reindex(P.index); P["BTC"]=b.pct_change(fill_method=None); I["BTC"]=(1+P["BTC"].fillna(0)).cumprod(); lib.R["BTC1"]=P["BTC"]-.0025/252; lib.ON["BTC1"]=lib.R["BTC1"]; lib.ID["BTC1"]=0.; FUND["BTC"]="BTC1"
    px=I["BTC"].where(P["BTC"].notna()); e=(sum((px>px.rolling(n).mean())*1. for n in(20,50,100,200))/4*(.2/ew(P["BTC"],32))).fillna(0); e=e.where(e.index>="2015-07-01",0)
    setu(BASE+["BTC"],{**C5,"BTC":1.}); W={}; o={}; D=(fam["dm"]+fam["dip"])/2
    for sh in(0,.2,.35):
        for k,tv in SZ: n=f"btc{sh}|{k}|{tv}"; W[n]=ens.cap_book((D*(1-sh)).assign(BTC=e*sh).loc["2012":],k,tv); o[n]=run_open(W[n],fee)[0]
    C=pd.DataFrame(o).loc["2015-07":]; _,p=rolling_pick(C,2018,PICK); w=pd.concat([W[p[2018]].loc[:"2017"]]+[W[n].loc[str(y)] for y,n in p.items()]); return w,run_open(w,fee)[0],p
def half(r,yrs,n=4000,blk=21,seed=3):
    """Chance that a block-bootstrapped account is ever 50% below its peak, or below half of the start."""
    g=np.random.default_rng(seed); x=np.log1p(r.to_numpy()); m=int(yrs*252/blk)+1; i=g.integers(0,len(x)-blk,(n,m)); s=x[(i[:,:,None]+np.arange(blk)).reshape(n,-1)].cumsum(1); pk=np.maximum.accumulate(np.maximum(s,0),1)
    return round(float(((pk-s).max(1)>=np.log(2)).mean())*100,1),round(float((s.min(1)<=-np.log(2)).mean())*100,1)
def rep(n,r,a,rows):
    r=r.loc[a:]; y=years(r); z=st(r); best=y.idxmax(); nb=st(r[r.index.year!=best]); rows.append(("final",n,a,z)); print(n.ljust(26),list(z.values()),"| no best year",best,nb["cagr"],nb["sh"],"| DD>=50% in 10y, below half of start:",half(r,10)); return y
if __name__=="__main__":
    rows=[]; wA,rA,pA=chainA(fam); y=rep("A rolling",rA,"2004",rows); print(y.to_dict()); print({k:v for k,v in pA.items() if k==2004 or v!=pA[k-1]})
    rep("A 2x cost",chainA(fam,fee=.001)[1],"2004",rows); rep("A same close+1 (late)",run(wA,2)[0],"2004",rows)
    one=wA.rename(columns={"TQQQ":"NDX","SOXL":"SOX","UPRO":"SPX","TMF":"LTB","UGL":"GLD"}); rep("A same weights, 1x funds",run_open(one)[0],"2004",rows)
    v=st(rA,"2004")["vol"]; L=v/st(R["NDX"],"2004")["vol"]; q=L*R["NDX"]-(L-1)*(R["cash"]+.015/252)-.009/252; print("lever",round(L,2)); rep("QQQ at the same vol",q,"2004",rows); rep("QQQ 1x",R["NDX"],"2004",rows)
    wB,rB,pB=chainB(); y=rep("B rolling (bitcoin)",rB,"2018",rows); print(y.to_dict(),pB[2018],pB[2022],pB[2026]); rep("A same years",rA,"2018",rows); rep("B 2x cost",chainB(.001)[1],"2018",rows); v=st(rB,"2018")["vol"]/st(R["NDX"],"2018")["vol"]; rep("QQQ same vol 2018+",v*R["NDX"]-(v-1)*(R["cash"]+.015/252)-.009/252,"2018",rows)
    print("Dec 2026",round(((1+rA["2026-12":]).prod()-1)*100,1),round(((1+rB["2026-12":]).prod()-1)*100,1),"QQQ",round(((1+R["NDX"]["2026-12":]).prod()-1)*100,1)); print("weights for the next open",wA.iloc[-1].round(2).to_dict(),wB.iloc[-1].round(2).to_dict())
    print("mean weights A",wA["2004":].mean().round(2).to_dict(),"turnover/yr",round(run_open(wA)[1]["2004":].mean()*252))
    for n,r,a in(("A",rA,"2004"),("B",rB,"2018")): r.loc[a:].rename("ret").rename_axis("date").to_csv(HERE/f"returns_leveraged_engine_{n}.csv")
    log(rows)
    if "luck" in sys.argv:
        g=np.random.default_rng(7); out=[]; n=len(fam["dip"])
        for i in range(120):
            s=int(g.integers(60,n-60)); f2=dict(fam); f2["dip"]=pd.DataFrame(np.roll(fam["dip"].to_numpy(),s,axis=0),fam["dip"].index,BASE); z=st(chainA(f2,sizes=[(2,.5),(3,.6),(4,.8)],mixes=[("dm",),("dip",),("tr",),("dm","dip"),("dip","tr")])[1],"2004")
            w2=pd.DataFrame(np.roll(wA.to_numpy(),s,axis=0),wA.index,wA.columns); z2=st(run_open(w2)[0],"2004"); out.append((z["cagr"],z["sh"],z2["cagr"],z2["sh"]))
        z=st(rA,"2004"); q=np.array(out); print("dips at random dates, whole procedure rerun: cagr 5/50/95",np.percentile(q[:,0],[5,50,95]).round(1),"share >= A",(q[:,0]>=z["cagr"]).mean(),"sharpe",np.percentile(q[:,1],[5,50,95]).round(2),(q[:,1]>=z["sh"]).mean()); print("whole book shifted: cagr",np.percentile(q[:,2],[5,50,95]).round(1),(q[:,2]>=z["cagr"]).mean(),"sharpe",np.percentile(q[:,3],[5,50,95]).round(2),(q[:,3]>=z["sh"]).mean())
