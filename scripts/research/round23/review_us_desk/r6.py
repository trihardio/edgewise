"""Main rebuild: corrected order cap; both scores; as described and as coded; compounding from $100,000."""
from r3 import *
ev=pd.read_parquet(H.parent/"us_desk/data/cand.parquet",columns=["j","a","a0","s","z","g"]); E=E_.merge(ev,on=["j","a0","a"],how="left",suffixes=("","_l")); Eo=E

def pack(sfx="",none=True,E=E,rdmask=None):
    fd=fdlots(none); f=fresh(E.age,none); rd=E[E.rd&f&(True if rdmask is None else rdmask)].copy(); se=E[E.se&f].copy(); c=tuple(k+sfx for k in "zsg"); rd["w"]=rdw(rd,c); se["w"]=rdw(se,c); return fd,rd,se
def show(n,p,h=HL,**k):
    a,i=run(*p,hedge=h,full=True,**k); st(n,a); m=yr>=2016; print("    RD",i["n"],"money",i["rdm"][m&(i["rdm"]>0)].mean().round(3),"RD sum",*[round(float(100*i["rd"][yr==Y].sum()),1) for Y in range(2016,2027)],"| sess",*[round(float(100*i["se"][yr==Y].sum()),1) for Y in range(2016,2027)],"| corr lab",np.corrcoef(a[m],lab[m])[0,1].round(3)); return a
if __name__=="__main__":
    out={}; P=pack(); PL=pack("_l"); PN=pack("",False)
    out["fd"]=a=run(P[0],hedge=HL); st("FD alone, hedge 63/126/0",a)
    out["mine"]=x=show("DESK my score",P); diff("over FD",x,a); out["mine2"]=show("  2x costs",P,cost=2.); out["labscore"]=show("DESK lab score",PL); out["lab2"]=show("  2x costs",PL,cost=2.)
    show("DESK, results must be found (as described)",PN); show("DESK, hedge 21/63 as described",P,h=HEDGE); show("DESK, always hedged",P,h=np.ones(T)); show("DESK, no session",(P[0],P[1])); show("DESK, no caps",P,rcap=9,scap=9)
    s16=int(np.searchsorted(days,np.datetime64("2016-01-01"))); out["grow"]=show("DESK, $100,000 in 2016 left to compound",P,grow=True,s0=s16); show("  2x costs",P,grow=True,s0=s16,cost=2.); show("DESK $300,000",P,size=3e5); show("DESK $1m",P,size=1e6)
    show("DESK RD charge 55 bps",P,rc=.0055); show("DESK RD charge 85 bps",P,rc=.0085,sc=.004); np.savez(H/"data/r6.npz",**out)
