"""Design look 3 (2017-2022 only): the 23-hour clock (half-hour slots) and the last half hour."""
import csv, warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from lib import G, B0
from nb import P, EW
W=csv.writer(open("trials.csv","a",newline=""))
def t(x): x=x[~np.isnan(x)]; return x.mean()/x.std()*len(x)**.5 if len(x)>20 else np.nan
C={}
for k in ("NQ","ES"):
    g=G(k,None,"2023-01-01"); p=P(g)
    o=pd.DataFrame(g.open).bfill(axis=1).to_numpy(); cl=pd.DataFrame(g.close).ffill(axis=1).to_numpy()
    ret=np.stack([ (cl[:,s+5]/o[:,s]-1)*1e4 for s in range(0,276,6)],1)   # 46 half hours from 18:00
    day=np.r_[np.nan,(p.x[:,-1]/p.Cp-1)[:-1]]/np.r_[np.nan,p.sig[:-1,-1]]
    late=np.r_[np.nan,(p.x[:,-1]/p.x[:,65]-1)[:-1]]                      # last hour of the day before
    dn,up=late<0,late>0
    C[k]=(ret,dn,up)
    lab=[f"{(18+s//2)%24:02d}{'30' if s%2 else '00'}" for s in range(46)]
    print("==",k,"slot: all bp(t) | after late selling | after late buying")
    for s in range(46):
        a,b,c=ret[:,s],ret[dn,s],ret[up,s]
        if max(abs(t(a)),abs(t(b)),abs(t(c)))>2: print(lab[s],f"{np.nanmean(a):5.1f}({t(a):4.1f}) {np.nanmean(b):5.1f}({t(b):4.1f}) {np.nanmean(c):5.1f}({t(c):4.1f})")
    W.writerow(["x3",f"{k} 46 clock slots x3 states","","",138])
    # last half hour: sign of the day so far, by its size
    for name,j in (("15:30",71),("15:00",65)):
        x=p.x[:,j]; m=x/p.Cp-1; z=m/p.sig[:,j]
        end=p.fill[:,78]/p.fill[:,j+1]-1
        r=np.sign(m)*end*1e4
        q=pd.qcut(np.abs(z),5,labels=False)
        print(f"{name}->16:00 with the day",f"all {np.nanmean(r):.1f}({t(r):.1f})"," by size",[f"{np.nanmean(r[q==i]):.1f}({t(r[q==i]):.1f})" for i in range(5)])
        up=m>0; print("   up days",f"{np.nanmean(r[up]):.1f}({t(r[up]):.1f}) down {np.nanmean(r[~up]):.1f}({t(r[~up]):.1f})")
        W.writerow(["x3",f"{k} {name} to close with the day, by size and side","","",8])
