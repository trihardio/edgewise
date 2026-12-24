"""The books when the order reaches the market late: every opening fill dearer by what the minute bars show (open_fill.parquet), the event's own minute price where there is one."""
from us import *
import fd, ins; from hedge import hedge, full
t=pd.read_parquet(D/"open_fill.parquet"); L,_=fd.load(); own=np.nan_to_num(np.load(D/"rel_age.npy"),nan=-1); x,Bi=ins.load(); rows=[]; B=fd.book(L); base=L["eo"].copy(); bi=Bi.eo.copy()
def late(book,j,i,eo,c,cut):
    q=t[(t.book==book)&(t.score>cut)]; z=(q[c]/q.op-1); z=z[z.abs()<.5]; m=z.mean(); own_={(a,b):v for a,b,v in zip(q.j,q.i,q[c]/q.op-1) if abs(v)<.5}; return eo*(1+np.array([own_.get((int(a),int(b)),m) for a,b in zip(j,i)])),m,len(own_)
for c in ("op","c1","c5","c15","c30","c60","hi5"):
    if c=="op": e,m,n=base,0,0; ei,mi,ni=bi,0,0
    else: e,m,n=late("filing",L["j"].astype(int),L["i"],base,c,.97); ei,mi,ni=late("insider",x.j.values.astype(int),x.i.values,bi,c,.95)
    B.eo=e; Bi.eo=ei
    for tag,k in (("fresh",own<3),("paper",None)):
        M,I=fd.grid(B,L,k); r=chain(M,pick(M)); h=hedge(*full(M,I))[0]; q=show(f"Filing Drift {tag} at {c} ({1e4*m:+.0f} bps, {n} own)",r); show("     hedged",h); rows.append(["late open",f"filing {tag} {c}",q["cagr"],q["sh"],""])
    r,v=ins.book(x,Bi); q=show(f"Insider at {c} ({1e4*mi:+.0f} bps, {ni} own)",r); rows.append(["late open",f"insider {c}",q["cagr"],q["sh"],""])
trial(rows)
