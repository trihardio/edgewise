"""Calendar spreads: long the priced contract, short the forward one. Plus basis-momentum on outrights."""
import numpy as np, pandas as pd, lib as L, copy, warnings; warnings.filterwarnings("ignore")
m, p = L.load(); b = L.Book(m, p)
s = p["spr"]; print("spread days per market >60%:", (s["2000":].notna().mean() > .5).sum())
# spread book: same engine with the spread as the instrument
q = dict(p); q["chg"] = s
sb = L.Book(m, q); sb.live = s.notna().rolling(10, min_periods=1).max() > 0
# two legs, cost per leg is the outright's cost in price units; expressed per unit of spread vol
ratio = (b.vol / sb.vol).clip(1, 200)
sb.cv = 2 * b.cv * ratio
print("median spread cost in spread-vol units:", (sb.cv["2010":].median()).round(2).sort_values().head(40).to_dict())
F = {}
cs = sb.cum; bp = (s / p["px"].abs().shift(1))
bmom = bp.rolling(252, min_periods=180).sum()
k = (p["carry"].ffill(limit=10) / b.vol / 16).ewm(span=60, min_periods=20).mean().clip(-5, 5)
fc = ((p["px"] - 0) * 0)
F["spr_long"] = cs.where(sb.live) * 0 + 1
F["spr_tsm252"] = np.sign(sb.z.rolling(252, min_periods=126).sum())
F["spr_ewmac32"] = (cs.ewm(span=32).mean() - cs.ewm(span=128).mean()) / sb.vol
F["spr_ewmac64"] = (cs.ewm(span=64).mean() - cs.ewm(span=256).mean()) / sb.vol
F["spr_carry"] = k
F["spr_bmom"] = bmom / bmom.rolling(1260, min_periods=250).std()
costly = sb.cv.rolling(250, min_periods=100).median()
Y = {}
for only in (None, ["Ags", "OilGas", "Metals"], ["Bond"], ["Equity", "FX"]):
    keep = m.index if only is None else m.index[m.cls.isin(only)]
    for n, f in F.items():
        for cc in (9, 0.3):
            f2 = f.where(costly < cc)[keep].reindex(columns=m.index)
            f2 = sb.norm(f2) if n != "spr_long" else f2
            y = sb.run(f2); g = sb.run(f2, gross=True)
            if cc == 0.3 or n == "spr_tsm252": print(f"{str(only)[:10]:10s} {n:12s} {cc} {L.row(y)} all {L.sr(y['1980':]):5.2f} gross {L.sr(g['1980':]):5.2f} lag1 {L.sr(sb.run(f2,lag=1)['1980':]):5.2f}")
            Y[f"{n}|{only and only[0]}|{cc}"] = y
# basis momentum on outrights
B = {"bmom": bmom / bmom.rolling(1260, min_periods=250).std(), "relbmom": (bmom - bmom.T.groupby(b.cls).transform("median").T) / bmom.rolling(1260, min_periods=250).std()}
for n, f in B.items():
    for only in (None, ["Ags", "OilGas", "Metals"]):
        f2 = b.norm(f if only is None else f[m.index[m.cls.isin(only)]].reindex(columns=m.index))
        y = b.run(f2); Y[n + str(only)] = y; print(f"{n:10s} {str(only)[:10]:10s} {L.row(y)} all {L.sr(y['1980':]):5.2f} 2x {L.sr(b.run(f2,k=2)['1980':]):5.2f}")
pd.DataFrame(Y).to_parquet(L.D / "Yspr.parquet")
