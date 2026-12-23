"""Slow versions of the currency signals, with and without the lira."""
import numpy as np, pandas as pd, net, fxp, base as B
from t_fx2 import *
G = fxp.G10; E = [c for c in R if c not in G]
sub = lambda z: z.drop(columns="USD").sub(z.USD, axis=0)
real = P - I; T = {}
T["carry"] = sub(P); T["real"] = sub(real); T["hike252"] = sub(P - P.shift(252)); T["hike126"] = sub(P - P.shift(126)); T["hike63"] = sub(P - P.shift(63)); T["dinfl12"] = sub(I - I.shift(252)); T["dreal252"] = sub(real - real.shift(252))
T["reer5y"] = -(Q - Q.rolling(1260, min_periods=750).mean()).drop(columns="USD"); T["mom12"] = np.log(S).diff(252); T["mom3"] = np.log(S).diff(63)
rk = lambda z: z.rank(axis=1, pct=True) - .5
def sig(z, U): z = z.reindex(columns=U).where(ok[U]); q = rk(z); return q.sub(q.mean(axis=1), axis=0).where(z.notna().sum(axis=1) >= 4).fillna(0)
C = {"real+hike252": rk(T["real"].where(ok)) + rk(T["hike252"].where(ok)), "carry+hike252": rk(T["carry"].where(ok)) + rk(T["hike252"].where(ok)), "carry+real+hike+reer": rk(T["carry"].where(ok)) + rk(T["real"].where(ok)) + rk(T["hike252"].where(ok)) + rk(T["reer5y"].reindex(columns=R.columns).where(ok))}
T.update(C)
if __name__ == "__main__":
    out = []
    for k, z in T.items():
        for un, U in dict(G10=G, EM=E, EMxTRY=[c for c in E if c != "TRY"], ALL=list(R)).items():
            q = sig(z, U); y = fxp.runm(q, R[U], fxp.BP, off=None); y0 = fxp.runm(q, R[U], fxp.BP, k=0, off=None); B.log("fx_macro_slow", f"{k} {un}", y["1996":])
            out.append([k, un, B.sr(y0["1996":]), *[B.sr(y[a:b]) for a, b in (("1996", "2003"), ("2004", "2009"), ("2010", "2017"), ("2018", "2022"), ("2023", "2026"))], B.sr(y["1996":]), y["1996":].mean() * 25200])
    o = pd.DataFrame(out, columns=["sig", "u", "gross", "96-03", "04-09", "10-17", "18-22", "23-26", "net", "%yr"]).round(2); print(o.to_string(index=False))
