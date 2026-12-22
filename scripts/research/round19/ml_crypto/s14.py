"""Stage 14: attack the mid-size book. Missing data as a tell, what it trades, which coins, delays, halves of the coin list."""
from sdf import *
P = Panel(); W = pd.read_parquet(ME / "data/wide.parquet")
cols = [c for c in W if c not in META and c[:2] not in ("L_", "M_") and c != "up14" and c not in POS]
W = W[cols + list(META)]; L0 = W[(W["rank"] > 60) & (W["rank"] <= 150)].reset_index(drop=True)
q = L0[P.idx.year.to_numpy()[L0.d.to_numpy().astype(int)] >= 2022]
miss = {c: (round(q[c].isna().mean() * 100, 1), round((q.y14[q[c].isna()].mean() - q.y14[q[c].notna()].mean()) * 100, 2)) for c in cols if q[c].isna().mean() > .002}
print("missing %, return gap missing-minus-present %:", miss)
def run(L, cs, k="ridge10", H=14, **kw):
    L = L.reset_index(drop=True); g = L.groupby("d"); L = L.copy()
    for c in cs: L[c] = (g[c].rank(pct=True) - .5).astype(np.float32)
    T, B = chain(Rff(P, L, cs, H, 0, top=9999), [k], cs, **kw); return T[k], B[k]
T, B = run(L0, cols); T.astype(np.float32).to_parquet(ME / "data/T14.parquet")
log("s14", "base 60-150 ridge10 H14", pnl(P, T)); log("s14", "gross of costs", pnl(P, T, 0)); log("s14", "2x cost", pnl(P, T, 2))
for lag in (2, 4, 8): log("s14", f"traded {lag - 1} days late", pnl(P, T, lag=lag))
w = T.shift(1).fillna(0)["2022":]; c = w * P.net["2022":]; s = c.sum(); s = s[s != 0].sort_values()
print("coins", len(s), "up", round((s > 0).mean(), 2), "top5", s.tail(5).round(3).to_dict(), "worst", s.head(3).round(3).to_dict(), "total", round(s.sum(), 3))
print("long", round(c.where(w > 0).sum().sum(), 3), "short", round(c.where(w < 0).sum().sum(), 3), "funding paid", round((w * P.fp["2022":]).sum().sum(), 3), "max weight", round(w.abs().max().max(), 3))
top = s.tail(10).index; T2 = T.copy(); T2[top] = 0; log("s14", "without its 10 best coins", pnl(P, T2))
sd = B.abs().sum(); b = (B / sd); print("weights now", b.iloc[:, -1].sort_values().round(3).iloc[[0, 1, 2, 3, 4, 5, -6, -5, -4, -3, -2, -1]].to_dict())
nospot = [c for c in cols if not c.startswith("sp") and c != "basis7"]; log("s14", "no spot facts", pnl(P, run(L0, nospot)[0]))
full = [c for c in nospot if c[:2] not in ("pr",)]; log("s14", "no spot, no premium facts", pnl(P, run(L0, full)[0]))
log("s14", "refit yearly", pnl(P, run(L0, cols, step=12)[0])); log("s14", "refit monthly", pnl(P, run(L0, cols, step=1)[0]))
rng = np.random.default_rng(1)
for i in range(4):
    keep = rng.permutation(len(P.cols)) < len(P.cols) // 2
    for nm, kk in (("a", keep), ("b", ~keep)): log("s14", f"half of the coins {i}{nm}", pnl(P, run(L0[kk[L0.s.to_numpy()]], cols)[0]))
for lo, hi in ((50, 130), (50, 170), (70, 150), (70, 170), (80, 150), (100, 200)):
    log("s14", f"rank {lo}-{hi}", pnl(P, run(W[(W["rank"] > lo) & (W["rank"] <= hi)], cols)[0]))
