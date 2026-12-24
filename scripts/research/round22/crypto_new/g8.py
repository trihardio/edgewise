"""Does the Gate effect survive when the side is guessed from the day's return (as Kraken forces us to do)? And is Gate's liquidation field clean by year?"""
from g2 import *
c = pd.DataFrame(P.c, P.idx, P.coin); c = c.loc[:, ~c.columns.duplicated()]; r = c.pct_change(fill_method=None).reindex(index=L.index, columns=L.columns)
o = O.rolling(14, min_periods=1).mean().where(lambda v: v > 1e4); n = 14
sg = (-(L + S) * np.sign(r)).rolling(n, min_periods=7).sum() / o; tr = (L - S).rolling(n, min_periods=7).sum() / o
line(P, sleeves(-P.fact(tr), U, 14), "true side", a); line(P, sleeves(-P.fact(sg), U, 14), "side guessed from the day", a)
hit = (np.sign(L - S) == -np.sign(r)).where((L + S) > 1000); print("guess right", hit.stack().groupby(level=0).mean().resample("YE").mean().round(2).to_dict())
b = pd.DataFrame({"median liq/OI a day": ((L + S) / O.where(O > 1e4)).median(axis=1), "zero share": ((L + S) == 0).where(O.notna()).mean(axis=1), "long share": L.sum(axis=1) / (L + S).sum(axis=1), "liq $m/day": (L + S).sum(axis=1) / 1e6, "OI $bn": O.sum(axis=1) / 1e9}); print(b.resample("QE").mean().round(4).to_string())
