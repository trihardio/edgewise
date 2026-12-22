"""Stage 8: outside the top 100, where nobody in earlier rounds traded this model; costs shown at 15 and 30 bps a side."""
from sdf import *
P = Panel(); W = pd.read_parquet(ME / "data/wide.parquet")
cols = [c for c in W if c not in META and c[:2] not in ("L_", "M_") and c != "up14" and c not in POS]; print(len(W), len(cols))
P.side_hi = np.where(P.side > 8e-4, 3e-3, 7e-4)
for nm, lo, hi in (("101-300", 100, 300), ("61-150", 60, 150), ("1-300", 0, 300)):
    L = W[(W["rank"] > lo) & (W["rank"] <= hi)].reset_index(drop=True)
    for c in cols:                                                                    # re-centre inside this slice
        L[c] = (L.groupby("d")[c].rank(pct=True) - .5).astype(np.float32)
    for H in (14,):
        T, _ = chain(Rff(P, L, cols, H, 0, top=9999), ["mean", "soft2", "ridge10"], cols)
        for k, X in T.items():
            x, tu = pnl(P, X, parts=True); log("s8", f"rank {nm} {k} H{H} to{tu['2022':].mean():.2f}", x)
            s = P.side; P.side = P.side_hi; log("s8", f"   30 bps", pnl(P, X)); P.side = s
