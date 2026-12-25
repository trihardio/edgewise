from desk import *
import sys
out={}
for none in (False,True):
    fd=fdlots(none); rd=E_[E_.rd&fresh(E_.age,none)&E_.eo.notna()].copy(); rd["w"]=rdw(rd); se=E_[E_.se&fresh(E_.age,none)].copy(); se["w"]=rdw(se); tag="none-found passes" if none else "results found only"
    p=rd[rd.w>0]; m=p.e0.map(lambda x:yr[x]>=2016); p=p[m]; nt=1/p.eo-1-.0025; q=se[(se.w>0)&(yr[se.e0]>=2016)]; print(tag,"RD trades",len(p),"days",p.e0.nunique(),"mean %.3f win %.2f"%(100*nt.mean(),(nt>0).mean()),"| sess",len(q),q.e0.nunique(),"mean %.3f win %.2f"%(100*(q.y1-.002).mean(),(q.y1>.002).mean()),"FD events",len(fd))
    if none: print("   the 'none found' rows alone: RD",(nt[p.age>63]).agg(["size","mean"]).round(4).tolist())
    a=run(fd); st(tag+" FD hedged",a); b,i=run(fd,rd,se,full=True); st(tag+" desk",b); print("   n",i["n"],"inv",i["inv"][yr>=2016].mean().round(2),"skipped",i["skipped"]); c=run(fd,rd,se,cost=2.); st(tag+" desk 2x cost",c); st(tag+" desk no session",run(fd,rd)); diff("desk v FD",b,a); out[tag+"|fd"]=a; out[tag+"|desk"]=b; out[tag+"|2x"]=c
np.savez(H/"data/r1.npz",**out)
