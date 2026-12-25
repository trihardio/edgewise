"""Why does round 22's 0.72 shrink when the days are matched properly? One change at a time."""
from lead import *
ch, r, cost, fx, w = data(); o11 = list(OLD11.values()); z = Z.cn_panel()["r"]; c22 = pd.DataFrame({b: z[a].reindex(r.index) for a, b in OLD11.items()}); R = r[o11]
nz = lambda s: (s / s.abs().rolling(250, min_periods=150).mean().shift(1)).clip(-2, 2); S = lambda d, m=47: d.rolling(63, min_periods=m).sum()
def go(nm, f): W, y, y2 = book(f, r, cost); show(nm, y, y2); log("why", nm, y, y2); return y
head(); a = go("as round 22: days without a Chinese price out", nz(S(c22 - R)))
b = go(" + West's move on Chinese holidays counted", nz(S(c22.fillna(0).where(c22.notna().rolling(10).max() > 0) - R)))
lv = (1 + z.fillna(0)).cumprod(); u = r.index.union(z.index); c3 = pd.DataFrame({b_: lv[a_].reindex(u).ffill().reindex(r.index).pct_change().where(c22[b_].notna()) for a_, b_ in OLD11.items()})
c = go(" + China's move on Western holidays counted", nz(S(c3 - R))); d = go(" + both", nz(S(c3.fillna(0).where(c22.notna().rolling(10).max() > 0) - R)))
h = c22.isna() & (c22.notna().rolling(10).max() > 0); print("Chinese holidays a year in the panel", float(h.COPPER["2019":].mean() * 252))
go(" yuan off, as round 22", nz(S(c22.sub(fx, axis=0) - R))); go(" yuan off, both holiday repairs", nz(S(c3.fillna(0).where(c22.notna().rolling(10).max() > 0).sub(fx, axis=0) - R)))
# the pieces: which goods carry it
for g in o11: y = run(size(nz(S(c22 - R)), R)[[g]].reindex(columns=R.columns).fillna(0), r, cost); print(f"   {g:9s} as round 22 {100*y['2018':].mean()*252:5.2f}% a year, repaired", f"{100*run(size(nz(S(c3.fillna(0).where(c22.notna().rolling(10).max() > 0) - R)), R)[[g]].reindex(columns=R.columns).fillna(0), r, cost)['2018':].mean()*252:5.2f}%")
