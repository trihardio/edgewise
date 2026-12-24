"""First look: delta-hedged premium of each Cboe option index by state of the two keys, three eras."""
from panel import *
P = pd.read_parquet(H / "data/panel.parquet"); ex = P.spx - P.rf
cor = P.COR1M.fillna(P.RC21); kv = pct(P.VIX); kc21 = pct(P.RC21); kci = pct(P.COR1M); kc3 = pct(P.COR3M)
term = (P.VIX / P.VIX3M).fillna(P.VIX / P.VIX.rolling(63).mean())
HX = {"PUT": P.PUT - P.rf - (-0 + P.pdelta.shift()) * ex}
for s in ("BXMD", "CNDR", "BFLY", "CMBO", "PUTY", "PPUT", "VXTH", "WPUT", "BXM"):
    x = P[s] - P.rf; b = (x.rolling(252).cov(ex) / ex.rolling(252).var()).shift(1); HX[s] = x - b * ex
HX["vx_short"] = -(P.vx - (P.vx.rolling(252).cov(ex) / ex.rolling(252).var()).shift(1) * ex) * .3
HX = pd.DataFrame(HX)
eras = {"92-05": ("1992", "2005"), "06-18": ("2006", "2018"), "19-26": ("2019", "2026")}
def tab(name, S):
    print("\n==", name); out = []
    for e, (a, b) in eras.items():
        for k in sorted(S.dropna().unique()):
            m = (S.shift(2) == k); x = HX[m].loc[a:b]          # known at close t, in at close t+1, earns from t+2
            out.append([e, k, int(m.loc[a:b].sum())] + [round(x[c].mean() / x[c].std() * 252 ** .5, 2) if x[c].notna().sum() > 60 else np.nan for c in HX])
    print(pd.DataFrame(out, columns=["era", "state", "days"] + list(HX)).to_string(index=False))
def two(a, b): return pd.Series(np.where(a.isna() | b.isna(), None, np.where(a > .5, "V+", "V-").astype(object) + np.where(b > .5, "C+", "C-").astype(object)), P.index)
tab("all", pd.Series("all", P.index)); tab("VIX rank x realised corr", two(kv, kc21)); tab("VIX rank x COR1M rank", two(kv, kci)); tab("VIX rank x COR3M rank", two(kv, kc3))
tab("term x realised corr", pd.Series(np.where(term < .95, "contango", np.where(term < 1, "flat", "back")).astype(object) + np.where(kc21 > .5, " C+", " C-").astype(object), P.index))
tab("VIX - rv21", pd.Series(np.where(P.VIX - P.rv21 > 4, "rich", np.where(P.VIX - P.rv21 > 1, "mid", "cheap")), P.index))
tab("COR1M - RC21 gap", pd.Series(np.where(P.COR1M.isna(), None, np.where(pct(P.COR1M - P.RC21) > .5, "implied rich", "implied cheap")), P.index))
tab("DSPX rank", pd.Series(np.where(P.DSPX.isna(), None, np.where(pct(P.DSPX) > .5, "disp+", "disp-")), P.index))
