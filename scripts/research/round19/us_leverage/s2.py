"""Short-term dip buying with the 3x fund, filled at the next open. Entry by RSI2, internal bar strength or losing streak."""
from sig import *
rows=[]; out={}
def state(en, ex, mx=10):
    en, ex = en.to_numpy(), ex.to_numpy(); s=np.zeros(len(en)); on=0; k=0
    for i in range(len(en)):
        if on:
            k+=1
            if ex[i] or k>=mx: on=0
        if not on and en[i] and not ex[i]: on=1; k=0
        s[i]=on
    return pd.Series(s, P.index)
T={"NDX":("TQQQ","QQQ","1999-06-01"),"SPX":("UPRO","SPY","1993-06-01")}
if __name__=="__main__":
    for u,(e,t,a) in T.items():
        px=I[u]; r2=rsi(px,2); c,h,l=[Y[z][t].reindex(P.index) for z in ("Close","High","Low")]; ibs=(c-l)/(h-l)
        dn=(P[u]<0).astype(int); streak=dn.groupby((dn==0).cumsum()).cumsum(); up5=px>px.rolling(5).mean(); up=P[u]>0
        reg={"all":pd.Series(True,P.index),"sma200":px>px.rolling(200).mean(),"un":(signals(u)["un_or_sma"]>0)}
        en={"rsi5":r2<5,"rsi10":r2<10,"rsi20":r2<20,"ibs.2":ibs<.2,"ibs.2rsi20":(ibs<.2)&(r2<20),"dn3":streak>=3,"dn2":streak>=2}
        for (en_n,E),(ex_n,X),(rn,G) in itertools.product(en.items(),{"ma5":up5,"up":up,"rsi60":r2>60}.items(),reg.items()):
            s=state(E&G,X); W=(s*1.0).to_frame(e); x,tt=run_open(W); m,_=run(W,lag=1); d,_=run(W,lag=2); k=f"dip {u} {en_n} x{ex_n} {rn}"; out[k]=x
            z=st(x,a); rows.append(("s2",k,a,z)); z2=[st(x,p,q) for p,q in ((a,"2009"),("2010","2017"),("2018","2026"))]
            print(k.ljust(32),*(f"{v:6.1f}" if i!=1 else f"{v:5.2f}" for i,v in enumerate(z.values())),"|"," ".join(f"{q['cagr']:5.1f}/{q['sh']:5.2f}" for q in z2),f"| moc {st(m,a)['sh']:.2f} d2 {st(d,a)['sh']:.2f} in {s[a:].mean():.2f} to {tt[a:].mean()*252:.0f}")
    pd.DataFrame(out).astype("float32").to_parquet("data/s2.parquet"); log(rows)
