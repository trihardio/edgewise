import sys; sys.path.insert(0,str(__import__("pathlib").Path(__file__).parent)); from book import *
SG={c:signals(c) for c in("BTC","ETH")}
def bk(fun,T,s,h=False,days=(4,),scale=1.,eng="M"):
    tot=0
    for c in SG:
        D=SG[c]; fr=np.where(np.isin(D.index.dayofweek,days)&fun(D))[0]; r,n=series(c,fr,T,STR[s],h,eng); tot=tot+.5*r/len(days)
    return tot["2021-07":]*scale
def show(nm,r): print(f"{nm:30s}"," ".join(f"{k}={v}" for k,v in st(r).items()),"|",yr(r))
for q in(0,.3,.4,.5,.6,.7,.8): show(f"-STD7 q{q}",bk(lambda D:D.p365>=q,7,"-STD"))
for d in range(7): show(f"-STD7 day{d}",bk(lambda D:D.p365>=.5,7,"-STD",days=(d,)))
show("-STD7 all days",bk(lambda D:D.p365>=.5,7,"-STD",days=range(7)))
show("IB7 all days",bk(lambda D:D.p365>=.5,7,"IB50/10",days=range(7)))
for w in(90,180): show(f"-STD7 w{w}",bk(lambda D:D[f'p{w}']>=.5,7,"-STD"))
show("vrp>0",bk(lambda D:D.vrp>0,7,"-STD")); show("vrp>10",bk(lambda D:D.vrp>10,7,"-STD"))
show("hi&vrp>0",bk(lambda D:(D.p365>=.5)&(D.vrp>0),7,"-STD")); show("hi&vrp<0",bk(lambda D:(D.p365>=.5)&(D.vrp<=0),7,"-STD"))
show("hi&dv7<0",bk(lambda D:(D.p365>=.5)&(D.dv7<0),7,"-STD")); show("hi&dv7>0",bk(lambda D:(D.p365>=.5)&(D.dv7>=0),7,"-STD"))
for k in("STD","C50"): show(f"lo {k}28",bk(lambda D:D.p365<.5,28,k)); show(f"lo<.25 {k}28",bk(lambda D:D.p365<.25,28,k))
show("lo&up C50 28",bk(lambda D:(D.p365<.5)&(D.up>=2),28,"C50")); show("lo&dn P50 28",bk(lambda D:(D.p365<.5)&(D.up<=1),28,"P50"))
show("up C50 28",bk(lambda D:(D.up>=2),28,"C50")); show("up C25 28",bk(lambda D:(D.up>=2),28,"C25"))
show("up hi -P50 7",bk(lambda D:(D.up>=2)&(D.p365>=.5),7,"-P50")); show("dn hi -P50 7",bk(lambda D:(D.up<2)&(D.p365>=.5),7,"-P50"))
