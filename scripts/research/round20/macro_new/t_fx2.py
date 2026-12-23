"""Emerging and developed currencies by policy rate, real rate, central bank moves and value, 1995 on. BIS daily rates; US leg subtracted."""
import numpy as np, pandas as pd, net, fxp, base as B, warnings; warnings.filterwarnings("ignore")
A = dict(EUR="XM", JPY="JP", GBP="GB", AUD="AU", CAD="CA", CHF="CH", NZD="NZ", SEK="SE", NOK="NO", MXN="MX", ZAR="ZA", PLN="PL", HUF="HU", CZK="CZ", ILS="IL", KRW="KR", INR="IN", BRL="BR", IDR="ID", PHP="PH", THB="TH", MYR="MY", TRY="TR", CLP="CL", COP="CO", CNY="CN")
fxp.BP.update(CLP=7, COP=8)
x = pd.read_parquet(net.D / "bis_xru.parquet"); pol = pd.read_parquet(net.D / "bis_pol.parquet"); cpi = pd.read_parquet(net.D / "bis_cpi.parquet"); reer = pd.read_parquet(net.D / "bis_reer.parquet")
days = pd.bdate_range("1990-01-01", "2026-12-15"); ecb = fxp.spot()
def ser(c): 
    s = 1 / x[A[c]] if A[c] in x else ecb[c] * np.nan
    s = s.reindex(days); return s
S = pd.DataFrame({c: ser(c) for c in A}); S["EUR"] = S.EUR.combine_first(ecb.EUR.reindex(days))
P = pd.DataFrame({c: pol[A[c]] for c in A}).assign(USD=pol.US).ffill(limit=45).reindex(days).ffill(limit=30) / 100
def mon(d, lagdays):
    d = pd.DataFrame({c: d[A[c]] for c in A if A[c] in d}).assign(USD=d.US); d.index = d.index + pd.offsets.MonthEnd(0) + pd.Timedelta(days=lagdays); return d.reindex(days.union(d.index)).ffill(limit=80).reindex(days)
I = mon(cpi, 45) / 100; Q = np.log(mon(reer, 25))
spotr = S.pct_change(fill_method=None); spotr = spotr.where(spotr.abs() < .25)
carry = (P.drop(columns="USD").sub(P.USD, axis=0)).clip(-.1, .6)
R = spotr + carry.shift(1) / 252; R = R.where(S.notna() & carry.notna())
# pegs and managed regimes: no trading while the rate barely moves
v = spotr.rolling(120, min_periods=80).std() * np.sqrt(252); ok = (v > .015) & (v < .6) & R.notna(); 
if __name__ == "__main__":
    print("years start", {c: str(R[c].first_valid_index())[:7] for c in R}); print("max day", R.abs().max().round(2).to_dict())
    G = fxp.G10; E = [c for c in R if c not in G]
    real = P - I; dP = lambda n: P - P.shift(n); f = {}
    f["carry"] = P.drop(columns="USD").sub(P.USD, axis=0); f["realrate"] = real.drop(columns="USD").sub(real.USD, axis=0)
    for n in (21, 63, 126, 252): f[f"hike{n}"] = dP(n).drop(columns="USD").sub(dP(n).USD, axis=0)
    f["d_infl12"] = -(I - I.shift(252)).drop(columns="USD"); f["d_real126"] = (real - real.shift(126)).drop(columns="USD").sub((real - real.shift(126)).USD, axis=0)
    f["reer5y"] = -(Q - Q.rolling(1260, min_periods=750).mean()).drop(columns="USD"); f["reer1y"] = (Q - Q.shift(252)).drop(columns="USD"); f["realcarry_mom"] = None
    mom = np.log(S).diff(252); f["mom12"] = mom; f["mom3"] = np.log(S).diff(63); f["realcarry_mom"] = f["realrate"].rank(axis=1, pct=True) - .5 + mom.rank(axis=1, pct=True) - .5
    out = []
    for k, z in f.items():
        z = z.reindex(columns=R.columns).where(ok)
        for un, U in dict(G10=G, EM=E, ALL=list(R)).items():
            q = z[U].rank(axis=1, pct=True); q = q.sub(q.mean(axis=1), axis=0).where(z[U].notna().sum(axis=1) >= 4)
            y = fxp.run(q.fillna(0), R[U].fillna(0), fxp.BP); y0 = fxp.run(q.fillna(0), R[U].fillna(0), fxp.BP, k=0); B.log("fx_macro_xs", f"{k} {un}", y["1996":])
            out.append([k, un, B.sr(y0["1996":]), *[B.sr(y[a:b]) for a, b in (("1996", "2003"), ("2004", "2009"), ("2010", "2017"), ("2018", "2022"), ("2023", "2026"))], B.sr(y["1996":])])
    o = pd.DataFrame(out, columns=["sig", "u", "gross", "96-03", "04-09", "10-17", "18-22", "23-26", "net"]).round(2); print(o.to_string(index=False))
