"""The refitted models against the paper's, same one seed, same rows (to 30 September 2026), all with the fresh rule."""
from us import *
import fd; from hedge import hedge, full
L,_=fd.load(); B=fd.book(L); own=np.load(D/"rel_age.npy"); fr=~(np.nan_to_num(own,nan=-1)>=3); n=160810; S={"paper (one seed)":np.load(RR/"round21/filing_drift_2/data/sc_qo_full.npz")["grand"]}|{f"{v}: {t}":np.load(D/f"sc_{v}.npz")["grand"] for v,t in (("A","fitted on fresh only"),("B","fresh only + trouble facts"),("C","all rows + trouble facts"))}; pad=lambda g:np.r_[g.astype("f8"),np.full(len(L["g"])-n,np.nan)]; rows=[]; r0=h0=None
g2=np.load(D/"g2.npy")
for nm,g in S.items():
    g=pad(g); Lx=dict(L); Lx["ok"]=L["ok"]&np.isfinite(g); M,I=fd.grid(B,Lx,fr,score=g); r=chain(M,pick(M)); h=hedge(*full(M,I))[0]; s=show(nm,r); show("     hedged",h); rows.append(["refit",nm,s["cagr"],s["sh"],"to 30 Sep 2026"])
    if r0 is None: r0,h0=r,h
    else: print("     ",dl(r,r0),"| hedged",dl(h,h0),"| rank agreement",np.corrcoef(g[:n][np.isfinite(g[:n])],L["g"][:n][np.isfinite(g[:n])])[0,1].round(2) if np.isfinite(L["g"][:n][np.isfinite(g[:n])]).all() else "")
trial(rows)
