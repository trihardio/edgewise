"""Volatility carry: short (0.5x a unit, SVXY style) and long the 30-day VIX futures index under term-structure gates."""
from sig import *
V=pd.read_parquet(HERE/"data/vxst.parquet").reindex(P.index); vx=V.vx.fillna(0); c=P["cash"]
x,z=P["VIX"],P["VIX3M"]; rv=P["SPX"].rolling(10).std()*1587; ct=V.f2/V.f1-1; iv=(x+0)
G={"always":x>0,"ctg":x<z,"ctg.95":x<.95*z,"ctg.9":x<.9*z,"fut>0":ct>0,"fut>5":ct>.05,"vrp>0":x>rv,"vrp>4":x>rv+4,"ctg&vrp":(x<z)&(x>rv+2),"ctg.95&dn":(x<.95*z)&(x<x.rolling(10).mean()),"ctg.95&up":(x<.95*z)&(I["SPX"]>I["SPX"].rolling(100).mean()),"spike_off":(x<z)&(x.shift(1)>z.shift(1)).rolling(10).max().astype(bool)}
B={"bwd":x>z,"bwd1.05":x>1.05*z,"fut<0":ct<0,"low&up":(x<15)&(x>x.rolling(10).mean()),"up5d":(x>x.shift(5)*1.15)}
def vol_ret(s,k,lag):
    h=s.shift(lag).fillna(0)*1.0; q=k*vx+(-0.0135/252)+(c if k<0 else c); t=(h-h.shift(1).fillna(0)*(1+q)).abs().clip(upper=1)*((h!=h.shift(1))|(h>0)*.02)
    return h*q+(1-h)*c-t*FEE*2
rows=[]; out={}
for n,g in list(G.items())+list(B.items()):
    k=-.5 if n in G else 1.
    for lag in(2,1):
        y=vol_ret(g.astype(float),k,lag); s=st(y,"2006-10-01"); nm=f"vol {n} k{k} lag{lag}"; out[nm]=y; rows.append(("s3",nm,"2006-10",s))
        e=(y-c); print(nm.ljust(28),list(s.values())," | ".join(f"{(e[a:b].mean()/e[a:b].std()*252**.5):.2f}" for a,b in(("2006-10","2012"),("2013","2018"),("2019","2026"))),"corrSPX",round(y.corr(P.SPX),2),"in",round(g["2006":].mean(),2))
pd.DataFrame(out).astype("float32").to_parquet("data/s3.parquet"); log(rows)
