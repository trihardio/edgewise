# perp trend vs options as leverage: same signal, weekly
import sys; sys.path.insert(0,str(__import__("pathlib").Path(__file__).parent)); from book import *
SG={c:signals(c) for c in("BTC","ETH")}
def show(nm,r): print(f"{nm:34s}"," ".join(f"{k}={v}" for k,v in st(r).items()),"|",yr(r))
def perp(sig):
    tot=0
    for c in SG:
        C=coin(c); D=SG[c]; w=sig(D).astype(float).shift(0).to_numpy(); r=np.zeros(len(w)); S=C.S; r[1:]=w[:-1]*(S[1:]/S[:-1]-1-C.fund[1:]); r-=np.abs(np.diff(np.r_[0,np.r_[0,w[:-1]]]))*PERP; tot=tot+.5*pd.Series(r,D.index)
    return tot["2021-07":]
def opt(sig,T,s,hold=None,per=None):
    tot=0
    for c in SG:
        D=SG[c]; fr=np.where((D.index.dayofweek==4)&sig(D))[0]; r,n=series(c,fr,T,STR[s],False,"M",hold=hold); tot=tot+.5*r
    return tot["2021-07":]
up=lambda D:D.up>=2; al=lambda D:D.up>=0
show("hold spot-perp",perp(al)); show("trend perp daily",perp(up))
for k in("C50","C25","CS50/20","-P50","-P25","RR25"):
    for T in(7,28): show(f"trend {k} {T}",opt(up,T,k))
show("trend: DVOL hi -P50 7, lo C50 28",opt(lambda D:up(D)&(D.p365>=.5),7,"-P50")+opt(lambda D:up(D)&(D.p365<.5),28,"C50"))
show("trend: DVOL hi -P50 7, lo perp",opt(lambda D:up(D)&(D.p365>=.5),7,"-P50")+perp(lambda D:up(D)&(D.p365<.5)))
show("trend only lo perp",perp(lambda D:up(D)&(D.p365<.5))); show("trend only hi perp",perp(lambda D:up(D)&(D.p365>=.5)))
show("wheel: always -P50 7",opt(al,7,"-P50")); show("hold + call write 25d 7",perp(al)+opt(al,7,"-C25"));show("hold + call write 25d 7 hi",perp(al)+opt(lambda D:D.p365>=.5,7,"-C25"))
