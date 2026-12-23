"""Central bank moves, real rates and inflation turns to each country's own bond and share index futures. BIS policy rates (daily) and CPI (45 days late)."""
from t_fx2 import P, I, days as D0, pol, cpi; import numpy as np, pandas as pd, base as B, net
EQ = dict(SP500="USD", NASDAQ="USD", RUSSELL="USD", DAX="EUR", EUROSTX="EUR", CAC="EUR", AEX="EUR", FTSE100="GBP", SMI="CHF", NIKKEI="JPY", TOPIX="JPY", SPI200="AUD", KOSPI="KRW"); BD = dict(US2="USD", US5="USD", US10="USD", US20="USD", BUND="EUR", BOBL="EUR", SHATZ="EUR", BTP="EUR", OAT="EUR", JGB="JPY", KR3="KRW", KR10="KRW"); MT = dict(GOLD="USD", SILVER="USD", COPPER="USD")
b = B.book(list(EQ) + list(BD) + list(MT), "1985"); days = b.z.index; Pz, Iz = P.reindex(days, method="ffill", limit=5), I.reindex(days, method="ffill", limit=5); real = Pz - Iz
S = {**{f"policy change {n}d": Pz.diff(n) for n in (63, 126, 252)}, **{f"inflation change {n}d": Iz.diff(n) for n in (126, 252)}, "real rate": real - real.rolling(1260, min_periods=500).mean(), "real rate change 252d": real.diff(252)}; rows = []
G = Pz[["USD", "EUR", "GBP", "JPY", "AUD", "CAD", "CHF", "SEK", "NZD", "NOK", "KRW", "BRL", "MXN", "INR", "ZAR"]]; S["share of central banks cutting 6m"] = pd.DataFrame({c: -np.sign(G.diff(126)).mean(axis=1) for c in Pz})
z = lambda x: (x / x.abs().rolling(1000, min_periods=250).mean()).clip(-2, 2)
for k, s in S.items():
    for nm, MP in dict(shares=EQ, bonds=BD, metals=MT).items():
        f = pd.DataFrame({m: z(s[c]) for m, c in MP.items()}).reindex(columns=b.z.columns).where(b.live); Y = B.single(b, f)[list(MP)]["1990":]; y = Y.sum(axis=1) / (f.shift(2)[list(MP)].abs() > 0).sum(axis=1).clip(lower=1); B.log("central_bank", f"{k} {nm}", y); rows.append((k, nm, B.sr(y), B.sr(y[:"2009"]), B.sr(y["2010":"2017"]), B.sr(y["2018":])))
print(pd.DataFrame(rows, columns="signal on SR 90-09 10-17 18-26".split()).round(2).to_string(index=False))
