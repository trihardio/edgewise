from unl import *
print("=====")
def port(lo,a,b,minage=60,iv=True,k=1.,hedged=True,evs=None):
    e=(E if evs is None else evs); e=e[(e.cliff>=lo)&(e.age>minage)].sort_values("day"); W=pd.DataFrame(0.,index=idx,columns=L.o.columns); n=0
    for key,d in zip(e.key,e.day):
        i=idx.get_indexer([d])[0]; s=max(i+a,0); z=min(i+b,len(idx))
        if s>=len(idx) or not L.live[key].iloc[s]: continue
        v=L.vol[key].iloc[s]; w=min(.10,.10*.06/v) if iv else .10
        W.iloc[s:z,W.columns.get_loc(key)]=-w; n+=1            # one position a coin, overlapping cliffs do not stack
    W=W.where(L.live,0.); g=-W.sum(axis=1); over=(g/1.).clip(lower=1.); W=W.div(over,axis=0); g=-W.sum(axis=1)
    x=L.pnl(W,k)
    if hedged: x=x+g*alt-k*g.diff().abs().fillna(0)*15e-4
    return x,n,g
if __name__=="__main__":
    for lo in (.05,.08,.1,.15,.25):
        for a,b in ((-30,0),(-30,-7),(-14,0),(-45,0),(-30,7)):
            x,n,g=port(lo,a,b); s=stat(x,"2021-01-01"); x2=port(lo,a,b,k=2.)[0]
            print(lo,(a,b),n,"gross %.2f"%g["2021":].mean(),"cagr %.1f sr %.2f dd %.1f sr2x %.2f"%(s["cagr"],s["sr"],s["dd"],stat(x2,"2021-01-01")["sr"]),years(x["2021":]))
    e=E[(E.cliff>=.15)&(E.age>60)]; r=[(k.split(":")[1],str(d.date()),round(c,2),round(win(k,d,-30,0)*100,1)) for k,d,c in zip(e.key,e.day,e.cliff)]
    print(sorted([z for z in r if z[3]==z[3]],key=lambda z:z[1]))
