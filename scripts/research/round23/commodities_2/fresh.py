"""Round 22's exact form (holiday slip included) on the years it never saw, 2006-2017; the slip itself as a signal; averages of all look-backs; the yearly choice."""
from lead import *
ch, r, cost, fx, w = data(); o11 = list(OLD11.values()); met = list(METALS.values()); al = o11 + met; ix = r.index
cn = cn_all(); hol = ~pd.Series(ix.isin(cn.index[cn.CU.notna()]), ix); print("Chinese holidays by year", hol.groupby(ix.year).sum()["2005":].to_dict() if False else hol["2005":].groupby(hol["2005":].index.year).sum().to_dict())
raw = pd.DataFrame({b: cn[a].reindex(ix) for a, b in (OLD11 | METALS).items()}); nz = lambda s: (s / s.abs().rolling(250, min_periods=150).mean().shift(1)).clip(-2, 2); S = lambda d, m=47: d.rolling(63, min_periods=m).sum()
def go(nm, f): W, y, y2 = book(f, r, cost); show(nm, y, y2); log("fresh", nm, y, y2); return live(y)
head()
for g, k in (("11", o11), ("5 metals", met), ("16", al)):
    go(f"{g} round 22's form", nz(S(raw[k] - r[k]))); go(f"{g} round 22's form, yuan off", nz(S(raw[k].sub(fx, axis=0) - r[k])))
    a = go(f"{g} the slip alone: West on Chinese holidays", nz(r[k].where(hol, 0.).where(ch[k].notna()).rolling(63, min_periods=47).sum()))
    go(f"{g} the slip alone, 250 days", nz(r[k].where(hol, 0.).where(ch[k].notna()).rolling(250, min_periods=200).sum()))
o = [c for c in C if c not in al]; go("other 14 Western goods: Chinese holidays 63", nz(r[C].where(hol, 0.)["2005":].rolling(63, min_periods=47).sum())[[c for c in C]])
