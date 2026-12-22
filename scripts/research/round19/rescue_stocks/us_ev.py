"""US shock events (point-in-time members): facts at the close of t, hedged return (stock minus beta x SPY) from the open of t+1. -> data/us_ev.parquet"""
from us_feat import *
Z = setup(); F = feats(Z); U = Z["U"]; O, H, L, C = (Z[k] for k in "OHLC"); sy = list(Z["sym"]); r = C / lag(C) - 1; gap = O / lag(C) - 1; es = F["evol"]
er = pd.read_parquet(D / "er.parquet"); a = pd.to_datetime(er.acc, utc=True).dt.tz_convert("America/New_York"); a = a.dt.tz_localize(None); dd = a.dt.normalize(); late = a.dt.hour >= 16
i = np.where(late, Z["dt"].searchsorted(dd, side="right"), Z["dt"].searchsorted(dd, side="left")); j = np.array([sy.index(s) for s in er.sym]); E = np.zeros(C.shape, "int8"); have = np.unique(j); E[:, have] = 1; ok = i < len(C); E[i[ok], j[ok]] = 2
E2 = np.where(E == 2, 2, np.where(lag(E.astype("float32")) == 2, 2, E))      # reaction day or the day after (8-K filed before the move is traded)
sh = np.zeros(C.shape, bool); m = U & np.isfinite(es) & ((np.abs(r) > np.maximum(.04, 2 * es)) | (np.abs(gap) > .04)); t, j = np.where(m); k = t < len(C) - 2; t, j = t[k], j[k]
d = pd.DataFrame({"t": t, "j": j, "day": Z["dt"][t], "sym": Z["sym"][j], "big": Z["big"][t, j], "ndx": Z["ndx"][t, j], "r": r[t, j], "gap": gap[t, j], "intra": (C / O - 1)[t, j], "er": E2[t, j]} | {n: v[t, j] for n, v in F.items()})
s = sy.index("SPY"); Cf = pd.DataFrame(C).ffill(limit=250).to_numpy("float32"); Of = np.where(np.isfinite(O), O, Cf); b = np.clip(F["beta"], .3, 2.5)[t, j]; sr = np.log(Cf / lag(Cf)); vix = Cf[:, sy.index("^VIX")]; d["vix"] = vix[t]
for h in (1, 3, 5, 10, 20, 40):
    e = np.minimum(t + h, len(C) - 1); x = Cf[e, j] / Of[t + 1, j] - 1; y = Cf[e, s] / Of[t + 1, s] - 1; d[f"x{h}"] = np.clip(x, -.9, 2); d[f"a{h}"] = np.clip(x, -.9, 2) - b * y; d.loc[t + h >= len(C), [f"x{h}", f"a{h}"]] = np.nan
d.to_parquet(D / "us_ev.parquet"); print(len(d), d.er.value_counts().to_dict())
