from venue import *
import json
OUT=R/"tests/fixtures/round19"
E=pd.read_pickle(D/"events_full.pkl"); E["d"]=[str(T0[i].date()) for i in E.i]
one=E[E.sym.str.startswith("1000")&(E.i>T0.searchsorted(pd.Timestamp("2024-10-01")))]; print(one[["d","ven","sym"]].tail(8).to_string())
c=E[(E.ven=="C")&(E.d>"2026-05-01")&(E.d<"2026-11-10")]; print(c[["d","ven","sym"]].tail(8).to_string())
B=re.compile("^(1000000|1000|1M)(?=[A-Z])")
want=[("2024-11-22","U","1000BONKUSDT",3),("2026-08-07","U","CAPUSDT",14),("2026-02-25","C","GWEIUSDT",14),("2026-12-08","B","FHEUSDT",3),("2026-12-08","U","STRKUSDT",3)]
c14=c.iloc[-1]; want.append((c14.d,"C",c14.sym,14)); f={}; meta=[]
for d,v,s,H in want:
    r=E[(E.d==d)&(E.ven==v)&(E.sym==s)].iloc[0]; i,j=int(r.i),int(r.j); a=leg(r,H,True,True); n=len(a)-1; k=f"{s}|{d}"
    stop=n<H*24; a=a[-1]+.0003*n/24; x=i+n
    if stop: a-=float(fu[x,j])*float(op[x,j])/float(op[i,j])      # the stamp of the hour after the stop: the live book is out by then
    m=members(i,41,100); m=m[np.isfinite(op[i,m])]
    f[k+"|coin"]=np.stack([np.asarray(q[i:x+1,j]) for q in (op,hi,cl,fu)]).astype(np.float32); f[k+"|hedge"]=np.asarray(op[i:x+1,m],np.float32)
    meta.append(dict(key=k,sym=s,day=d,venue={"U":"upbit","B":"bithumb","C":"coinbase"}[v],hold=H,hours=n,stopped=bool(stop),qv=float(r.qv),names=[S[q] for q in m],want=float(a),lab=float(leg(r,H,True,True)[-1])))
    print(k,H,n,stop,round(a,4))
np.savez_compressed(OUT/"venue_fade.npz",meta=json.dumps(meta),**f)
# cascade
import cascade as C
f={}; meta=[]
for d in ("2022-11-08 05","2024-12-20 11","2025-10-10 21"):
    t=int(T0.searchsorted(pd.Timestamp(d))); e,x,q,n=C.path(t,"41-100",24); a=t-31; names={}
    for h in (a,x):
        k=C.KP[C.mon[h]]; jj,rk=C.MEM[k]; o=["-"]*100
        for u,w in zip(jj,rk):
            if w<=100: o[w-1]=S[u]
        names[str(C.mon[h])]=[z if z!="-" else f"BYBIT-ONLY-{y}" for y,z in enumerate(o)]
    al=sorted({z for v in names.values() for z in v if z in J}); jj=[J[z] for z in al]; k=d.replace(" ","T")
    f[k+"|open"]=np.asarray(op[a:x+1,jj],np.float32); f[k+"|close"]=np.asarray(cl[a:x+1,jj],np.float32); f[k+"|fund"]=np.asarray(fu[a:x+1,jj],np.float32); f[k+"|traded"]=np.asarray(qv[a:x+1,jj])>0
    z=C.cum(C.SIG["mix"],4)[t]; meta.append(dict(key=k,first=int(T[a].timestamp()//3600),names=names,syms=al,signal=int(T[t].timestamp()//3600),coins=int(n),fall=float(z),want=float(q[-1]))); print(d,n,z,q[-1])
np.savez_compressed(OUT/"cascade_rebound.npz",meta=json.dumps(meta),**f)
