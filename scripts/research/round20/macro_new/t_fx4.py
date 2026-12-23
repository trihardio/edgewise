"""Stress the policy-rate currency book: add roubles, Peru, Romania, Iceland; cut the carry earned; other baskets; how many currencies make it; futures-only currencies."""
import sys; import pandas as pd, numpy as np, net, fxp, base as B
import importlib; src = open(net.D.parent / "t_fx2.py").read().replace('CNY="CN")', 'CNY="CN", RUB="RU", PEN="PE", RON="RO", ISK="IS")').replace("CLP=7, COP=8", "CLP=7, COP=8, RUB=10, PEN=8, RON=6, ISK=10"); exec(compile(src.split('if __name__')[0], "fx2", "exec"))
print("missing policy or price:", [c for c in A if R[c].notna().sum() < 500], "RUB last", R.RUB.last_valid_index(), "RUB 2022 Feb-Mar", round(float((1 + R.RUB["2022-02":"2022-03"].fillna(0)).prod() - 1), 2), {c: str(P[c].last_valid_index())[:10] for c in ("RUB", "PEN", "RON", "ISK")})
sub = lambda z: z.drop(columns="USD").sub(z.USD, axis=0); rk = lambda z: z.rank(axis=1, pct=True) - .5
G = fxp.G10; E = [c for c in R if c not in G]; car, hk = sub(P), sub(P - P.shift(252)); out = []
def go(nm, z, U, rr=R, every=21, k=1.0, cap=None, lng=False):
    z = z.reindex(columns=U).where(ok[U]); q = rk(z); q = q.sub(q.mean(axis=1), axis=0).where(z.notna().sum(axis=1) >= 4).fillna(0)
    if lng: q = q.clip(lower=0)
    y = fxp.runm(q, rr[U], fxp.BP, every=every, off=None, k=k); B.log("fx_carryhike_stress", nm, y["1996":]); w = y["1996":]; yy = w.groupby(w.index.year).sum() * 100
    out.append([nm, w.mean() * 25200, w.std() * 1587, B.sr(w), B.sr(y["1996":"2009"]), B.sr(y["2010":"2017"]), B.sr(y["2018":]), 100 * ((1 + w).cumprod() / (1 + w).cumprod().cummax() - 1).min(), (yy > 0).sum()]); return y
CH = rk(car.where(ok)) + rk(hk.where(ok)); OLD = [c for c in R if c not in ("RUB", "PEN", "RON", "ISK")]
base = go("26 currencies", CH[OLD], OLD); allc = go("plus RUB PEN RON ISK", CH, list(R)); go("same, 2x costs", CH, list(R), k=2)
hair = spotr + (carry - .15 * carry.abs()).shift(1) / 252 - .0; go("carry earned cut 15%", CH, list(R), rr=hair.where(R.notna()))
go("spot moves only, no carry", CH, list(R), rr=spotr.where(R.notna()))
EM = [c for c in E if c != "TRY"]; go("EM without TRY", CH, EM); go("EM without TRY and RUB", CH, [c for c in EM if c != "RUB"])
FUT = ["EUR", "JPY", "GBP", "AUD", "CAD", "CHF", "NZD", "SEK", "NOK", "MXN", "ZAR", "PLN", "HUF", "CZK", "ILS", "BRL", "TRY"]; y17 = go("17 a retail broker trades (no NDF; BRL future)", CH, FUT); go("same without TRY", CH, FUT[:-1])
go("hold 63 days", CH, list(R), every=63); go("long side only", CH, list(R), lng=True); go("carry only", rk(car.where(ok)), list(R)); go("hike only", rk(hk.where(ok)), list(R))
print(pd.DataFrame(out, columns="version %yr vol SR 96-09 10-17 18-26 maxDD yrs>0".split()).round(2).to_string(index=False)); print((base["1996":].groupby(base["1996":].index.year).sum() * 100).round(1).to_dict()); base.rename("ret").to_frame().to_parquet(net.D / "s_fxch.parquet"); y17.rename("ret").to_frame().to_parquet(net.D / "s_fxch17.parquet"); allc.rename("ret").to_frame().to_parquet(net.D / "s_fxch30.parquet")
