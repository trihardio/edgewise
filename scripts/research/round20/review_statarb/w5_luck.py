"""Weekend: luck by weekend sign flips on the no-choice average; without crypto-linked names; following instead of fading; later exits."""
import itertools, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from w1_panel import *
D, TR = pd.read_pickle(OUT / "wk.pkl"); rng = np.random.default_rng(0)
W = pd.DataFrame({k: v.groupby("wk").r.sum() / 10 for k, v in TR.items()}).fillna(0); m = W.mean(axis=1)
for nm, z in (("Jul-Dec", m[m.index.month >= 7]), ("all 2026", m)):
    f = (rng.choice([-1, 1], (20000, len(z))) * z.to_numpy()).sum(1); print(nm, "weekends", len(z), "won", int((z > 0).sum()), "sum", round(100 * z.sum(), 1), "t", round(z.mean() / z.std() * len(z) ** .5, 2), "coin flip as good", round((f >= z.sum()).mean(), 3), "without best 3", round(100 * (z.sum() - z.nlargest(3).sum()), 1))
CR = {"MSTRUSDT", "MSTUUSDT", "BMNRUSDT", "CYPHUSDT", "COINUSDT", "CONLUSDT", "MSTZUSDT", "BMNUUSDT", "CRCLUSDT", "SBETUSDT", "MARAUSDT", "RIOTUSDT", "HOODUSDT", "IRENUSDT", "CLSKUSDT", "GLXYUSDT", "IBITUSDT"}
def m30(tr): return pd.DataFrame({k: v[~v.s.isin(CR)].groupby("wk").r.sum() / 10 for k, v in tr.items()}).fillna(0).mean(axis=1)
z = m30(TR); z2 = z[z.index.month >= 7]; print("crypto-linked names in file:", sorted(CR & set(O.columns))); print("without crypto-linked names, Jul-Dec sum", round(100 * z2.sum(), 1), "t", round(z2.mean() / z2.std() * len(z2) ** .5, 2))
fo = {k: run(*k, sgn=-1) for k in [(0, .03, "Mon09"), (0, .04, "Mon14"), (1, .02, "Mon09")]}; print("following instead of fading:", {k: round(100 * v[v.wk.dt.month >= 7].r.sum() / 10, 1) for k, v in fo.items()}, "fading:", {k: round(100 * TR[k][TR[k].wk.dt.month >= 7].r.sum() / 10, 1) for k in fo})
rt = {k: v[v.wk.dt.month >= 7].groupby("side").r.agg(["size", "mean"]).round(4).to_dict("index") for k, v in TR.items() if k == (0, .03, "Mon09")}; print("by side", rt)
