import sys; sys.path.insert(0, "scripts/research/round20/review_carry")
import cc, time, pandas as pd
print(len(cc.C), "coins"); 
for N, sl, ho, le, sw in [(7,10,20,0,True),(14,10,20,.5,True),(7,10,10,.5,False)]:
    t=time.time(); pre=cc.prep(N); T=[]; r=cc.run(pre,sl,ho,le,sw,trades=T); print(N,sl,ho,le,sw,*cc.stats(r),len(T),"trades",round(time.time()-t,1),"s")
    r21=r["2021":]; print("   from 2021", cc.stats(r21)[0], "Dec26 %.2f"%(((1+r["2026-12":]).prod()-1)*100))
