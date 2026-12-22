"""Absolute forecasts as the bear switch, and the model inside the leaders list."""
from bk import *; from model import px; from grid import scores
p = px(); L = pd.read_parquet(D / "long.parquet", columns=["i", "j", "smooth", "hi250", "ma50"]); a, b = p["idx"].searchsorted(pd.Timestamp("2010-01-01")), len(p["idx"]); G = gates(p); ex = trails(p); S = scores(p, L)
raw = wide(p, L, np.load(D / "pred_lgb_tr.npy")); out = []; C = pd.DataFrame(p["Cf"]); near = (C >= .95 * C.rolling(250, min_periods=200).max()).to_numpy(); m50, m200 = C.rolling(50).mean().to_numpy(), C.rolling(200).mean().to_numpy(); lead = near & (m50 > m200) & (p["Cf"] > m50); st = S["smooth"] >= .9
def go(n, W, **kw):
    r, T, inv, tu = sim(p, W, a, b, full=True, **kw); r = r[r.index.year >= 2011]; out.append((n, *met(r), met(r[~r.index.year.isin([2021, 2025])])[0], round(inv.mean(), 2), round(tu, 1), round(100 * T.ret.mean(), 1), " ".join(str(v) for v in years(r).values())))
for n in ("ranktrend", "exctrend", "allsm"):
    for th in (-.02, 0, .02, .04): go(f"{n} week, forecast>{th}", np.where(raw > th, S[n], np.nan), every=5, keep=3.); go(f"{n} trail, forecast>{th}", np.where(raw > th, S[n], np.nan), exit=ex)
for n in ("smooth", "rank", "exc", "trend", "exctrend", "all", "allsm"):
    go(f"leaders list by {n}", np.where(lead & st, S[n], np.nan), exit=ex, gate=G["br40"]); go(f"uptrend+near high by {n}", np.where(lead, S[n], np.nan), exit=ex, gate=G["br40"], minpct=.7)
print(pd.DataFrame(out, columns="what cagr sh dd ex2125 inv turn mean years".split()).to_string(index=False))
