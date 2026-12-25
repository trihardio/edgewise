"""My simulator and list with the lab's day score, and the reverse; correlation of the two scores."""
from r3 import *
ev=pd.read_parquet(H.parent/"us_desk/data/cand.parquet",columns=["j","a","a0","s","z","g","ok","r1","age","pm","mn","e0"]); ev=ev[(ev.ok|ev.pm)]
E=E_.merge(ev,on=["j","a0","a"],how="left",suffixes=("","_l")); q=E[E.rd&fresh(E.age,True)]; print("RD rows mine",len(q),"in lab's list",(q.ok==True).sum(),"lab ok with opening",int((ev.ok&ev.r1.notna()&(ev.e0>=1200)).sum())); print("score corr s",q.s.corr(q.s_l).round(3),"z",q.z.corr(q.z_l).round(3),"g",q.g.corr(q.g_l).round(4))
y=yr[q.e0]>=2016
for k in ("s","z","g"):
    for x,n in ((q[k],"mine"),(q[k+"_l"],"lab")):
        for c in (.90,.95,.98): m=(x>c)&y; v=1/q.eo[m]-1; o=[f"{100*v[yr[q.e0[m]]==Y].mean():.1f}" for Y in range(2016,2027)] if c==.95 else ""; print(k,n,c,int(m.sum()),"mean open to close %.2f%%"%(100*v.mean()),*o)
fd=fdlots(True); out={}
for sfx in ("","_l"):
    rd=E[E.rd&fresh(E.age,True)].copy(); se=E[E.se&fresh(E.age,True)].copy(); cols=("z"+sfx,"s"+sfx,"g"+sfx); rd["w"]=rdw(rd,cols); se["w"]=rdw(se,cols); a,i=run(fd,rd,se,hedge=HL,full=True); st("desk with score "+(sfx or "mine"),a); out["d"+sfx]=a; print("   n",i["n"],"RD money",i["rdm"][i["rdm"]>0].mean().round(3),"RD sum",[round(100*i["rd"][yr==Y].sum(),1) for Y in range(2016,2027)],"sess",[round(100*i["se"][yr==Y].sum(),1) for Y in range(2016,2027)]); st("   2x costs",run(fd,rd,se,hedge=HL,cost=2.)); print("   corr with lab",np.corrcoef(a[yr>=2016],lab[yr>=2016])[0,1].round(3))
np.savez(H/"data/r4.npz",**out)
