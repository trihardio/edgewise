"""Final accounts. (1) fresh Filing Drift paying 10 and 30 bps more for the real opening auction; (2) Report Day (evening first, long) on the cash that fresh Filing Drift leaves free, never over 1x; (3) the same with the index by the fund-flow clock in the rest. Trading-day statistics of Report Day; returns files."""
from us import *
import fd; from hedge import hedge
from final_fd_core import nested
L,_=fd.load(); own=np.nan_to_num(np.load(D/"rel_age.npy"),nan=-1); NS=(99,2,3,4,6,11); rows=[]; z=np.load(D/"rd_all_long_20.npz"); rd,w,rd2=z["r"],z["w"],z["r2"]; m=yr>=2016
q=show("Report Day, evening first, long",rd); show("     2x costs",rd2); x=(rd-TB)[m&(w>0)]; print("     trading days",len(x),"green %",(100*(x>0).mean()).round(1),"mean when up/down %",(100*x[x>0].mean()).round(2),(100*x[x<0].mean()).round(2)); xw=pd.Series((rd-TB)[m]).groupby(days[m].astype("datetime64[W]")).sum(); xm=pd.Series((rd-TB)[m]).groupby(mon[m]).sum(); print("     over bills: weeks with trades green",(100*(xw[xw!=0]>0).mean()).round(1),"months",(100*(xm[xm!=0]>0).mean()).round(1))
save("report_day_evening_first",rd); keep={}
for tag,ex in (("open as in the table",0.),("10 bps worse",.0005),("30 bps worse",.0015)):
    B=Book(L["j"].astype(int),np.maximum(L["i"],0),L["eo"],L["hs"]+.0005+ex,L["g"]); G={n:fd.grid(B,L,own<n) for n in NS}; b=chain(G[99][0],pick(G[99][0])); r,v,_=nested(G,2016,NS); r5,v5,_=nested(G,2015,NS); h=hedge(r5,v5)[0]; b5=hedge(*chain(G[99][0],pick(G[99][0],first=2015),G[99][1]))[0]; show(f"paper's Filing Drift, {tag}",b); show("     hedged",b5); s=show("fresh, limit chosen each January",r); print("     ",dl(r,b)); s2=show("     hedged",h); print("     ",dl(h,b5),flush=True); rows+=[["auction loss",tag,s["cagr"],s["sh"],""],["auction loss",tag+" hedged",s2["cagr"],s2["sh"],""]]; keep[ex]=(r,v,h,b,b5)
r,v,h,b,b5=keep[.0005]; save("filing_drift_fresh",r); save("filing_drift_fresh_hedged",h); save("filing_drift_paper_base",b); save("filing_drift_paper_base_hedged",b5)
f=np.minimum(1,np.maximum(1-v,0)/np.maximum(w,1e-9)); add=np.where(w>0,(rd-TB)*np.minimum(f,1),0); print("days on which Report Day had to shrink",((f<1)&(w>0)&m).sum(),"of",((w>0)&m).sum(),"daily correlation of the two over bills",np.corrcoef((rd-TB)[m],(h-TB)[m])[0,1].round(3))
for nm,base in (("fresh",r),("fresh hedged",h)):
    s=show(f"{nm} + Report Day",base+add); print("     ",dl(base+add,base),"green",np.round(s["green"],1)); rows.append(["stack",nm,s["cagr"],s["sh"],""])
np.save(D/"fresh_inv.npy",v); save("us_report_desk",h+add); trial(rows)
