"""Report Day with three scores (21-day score g, day score s, both z). January choice of the best five among all versions, the plain mean of all versions, costs, late opening, luck."""
from us import *
import fd, reportday as R
from reportday import *
n0=len(np.load(D/"dayscore.npz")["s"]); pad=lambda x: np.r_[x,np.full(len(g)-n0,np.nan)]; s=pad(np.load(D/"dayscore.npz")["s"].astype("f8")); z=pad(np.load(D/"dayblend.npy").astype("f8")); SC={"g":g,"s":s,"z":z}
V2=[v for v in V if v[6]=="fresh"]; ALL=[(k,)+v for k in SC for v in V2]
def mats(c=1.,late=None):
    o=[grid(c,np.where(np.isfinite(x),x,.5),late,V2) for x in SC.values()]; return np.vstack([a for a,_ in o]),np.vstack([b for _,b in o])
if __name__=="__main__":
    M,W=mats(); M2,_=mats(2.); ye=yr>=2016; rows=[]; print("versions",len(ALL)); keep={}
    for sd in ("long","short","both"):
        k=np.array([q for q,v in enumerate(ALL) if v[6]==sd]); C=pick(M[k]); r,w=chain(M[k],C,W[k]); q=show(f"{sd}: best five each January",r); print("     used",w[ye].mean().round(3),"days",(w[ye]>0).mean().round(2),"biggest day",w[ye].max().round(2),"green",np.round(q["green"],1),"choice 2026",[ALL[k[a]] for a in C[2026]]); q2=show("     2x costs",chain(M2[k],C)); show("     mean of all versions",M[k].mean(0)); keep[sd]=r; keep[sd+"_w"]=w; rows.append(["report day 2",sd,q["cagr"],q["sh"],f"{len(k)} versions, 2x costs {q2['cagr']:.1f}"])
        for sc in SC: kk=np.array([a for a in k if ALL[a][0]==sc]); show(f"     mean of versions on score {sc}",M[kk].mean(0))
    np.savez(D/"reportday2.npz",**keep); trial(rows)
