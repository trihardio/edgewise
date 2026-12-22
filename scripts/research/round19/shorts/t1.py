from grid1 import *
weak=FI["weak"]; both=(btc+alt)/2
def go(tag,w,di,kw,gap=0,risk=.01,cap=.1,coin=None,gross=2.,fi=weak,k=1.):
    sig=(L.age_own>=w[0])&(L.age_own<=w[1])&fi&L.live&(L.qv>3e5); T,M=run(D,sig,di,k=k,gap=gap,**kw)
    for hn,hd,hk in (("btc",btc,1),("alt",alt,2),("mix",both,1.5)):
        inf=[]; x=book(T,M,risk,cap,gross,hd,hk*k,end="2026-11-30",coin=coin,info=inf); g=np.array(inf)[366:]
        s=summ(T,x,"2021-01-01"); print(tag,hn,s["n"],s["R"],"cagr",s["cagr"],"sr",s["sr"],"dd",s["dd"],"gross %.2f max %.2f pos %.0f"%(g[:,1].mean(),g[:,1].max(),g[:,2].max()),s["yrs"],flush=True)
if __name__=="__main__":
    H=EX["h60t"]; W=(3,45)
    go("base v0",W,DI["hh5"],EX["v0"])
    for g in (1,3,5): go(f"tranche{g} v0",W,DI["hh5"],EX["v0"],gap=g,risk=.003*g**.7,coin=.1)
    for g in (1,3): go(f"tranche{g} h60t 2v",W,DI["2v"],H,gap=g,risk=.003*g**.7,coin=.1)
    for g in (1,3): go(f"tranche{g} v0 2v",W,DI["2v"],EX["v0"],gap=g,risk=.003*g**.7,coin=.1)
    go("2x cost tranche3 v0",W,DI["hh5"],EX["v0"],gap=3,risk=.0065,coin=.1,k=2.)
