import sys, io, contextlib, numpy as np, pandas as pd
sys.argv = ["x", sys.argv[1]]; import os; H = os.getcwd()
with contextlib.redirect_stdout(io.StringIO()): import rv_fix as F
fx = F.fx; R = F.R; R.r = fx; M = {y: R.cell(*c) for y, c in F.CH.items()}; L = []
for y, z in M.items(): cut = pd.Timestamp(f"{y}-01-01").timestamp(); z = z.assign(base=F.P.pay(z)); L.append(z[(z.ts >= cut) & (z.ts < cut + 365 * 86400)])
L = pd.concat(L).drop_duplicates("id"); L["roi"] = R.roi(L)
os.chdir(H); sys.path.insert(0, H)
with contextlib.redirect_stdout(io.StringIO()): import rv_recon as Q
m = Q.chosen(True); m = m[m.yes.isin([0., 1.])]
j = L[["id", "ts", "roi", "last", "H", "cum", "win", "base", "tout"]].merge(m[["id", "t", "ret", "p", "usd", "yes", "fill", "close", "big"]], on="id", how="outer")
b = j.roi.notna() & j.ret.notna(); print("both", b.sum(), "lab only", (j.ret.isna()).sum(), "mine only", (j.roi.isna()).sum()); print("both: lab", round(j[b].roi.mean(), 4), "mine", round(j[b].ret.mean(), 4), "same week", (j[b].ts == j[b].t).mean().round(3), "same answer", (j[b].win == j[b].yes).mean(), "fill gap c", ((j[b].fill - j[b].base) * 100).mean().round(2))
print("lab only roi", round(j[j.ret.isna()].roi.mean(), 3), "mine only", round(j[j.roi.isna()].ret.mean(), 3), "yes", round(j[j.roi.isna()].yes.mean(), 3))
a = pd.read_parquet("data/rv_panel.parquet", columns=["id", "t", "px_le", "px_safe"]); W = pd.concat([pd.read_parquet(F.LAB / f"data/{s}_weekly.parquet", columns=["id", "ts"]) for s in ("pm_all", "pm_all4")]); wk = set(zip(W.id, W.ts))
x = j[j.roi.isna()]; inw = [k in wk for k in zip(x.id, x.t)]; print("mine only, in lab's weekly file:", sum(inw), "missing from it:", len(x) - sum(inw), "roi of missing", round(x.ret[[not v for v in inw]].mean(), 3), "yes", round(x.yes[[not v for v in inw]].mean(), 3))
dt = (x.close - x.t) / 86400; print("missing: days to close", dt[[not v for v in inw]].describe().round(1).to_dict())
s, _ = R.account(L[L.id.isin(m.id)]); R.rep(s, "lab simulator, shared bets")
z = m.rename(columns={}); S = Q.S; d = S.account(m[m.id.isin(L.id)], S.Y(2025), pd.Timestamp("2026-12-22").timestamp(), .015)[0]; print("my simulator, shared bets", S.stats(d))
fk = fx.set_index(["id", "ts"]); fk = fk[~fk.index.duplicated()]; why = []; rk = R.r
for v, k in zip(x.itertuples(), inw):
    if not k: why.append(("not in weekly file", v.ret)); continue
    if (v.id, v.t) not in fk.index: why.append(("lab panel has no row", v.ret)); continue
    q = fk.loc[(v.id, v.t)]; lo, hi = (.2, .5) if v.t < Q.S.Y(2026) else (.35, .5)
    why.append(("outside band edge" if not lo <= q["last"] < hi else "dollars" if q["cum"] < 5000 else "horizon edge" if not 10 <= q.H < 45 else "event top-3 order or earlier year", v.ret))
print(pd.DataFrame(why, columns=["why", "roi"]).groupby("why").roi.agg(["size", "mean"]).round(3))
