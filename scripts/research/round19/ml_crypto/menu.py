"""The whole menu: 8 size slices x 3 holds x (5 linear mixes + 3 random-feature mixes). Targets saved per cell, one line per cell in the log."""
from sdf import *
SL = ((0, 100), (0, 150), (20, 100), (40, 120), (40, 150), (60, 150), (60, 200), (80, 200)); HS = (7, 14, 28)
LIN = ["mean", "soft2", "ridge3", "ridge10", "ridge30"]; LAM = (10., 100., 1000.)


def slice_(W, lo, hi, cols):
    L = W[(W["rank"] > lo) & (W["rank"] <= hi)].reset_index(drop=True); g = L.groupby("d")
    for c in cols:
        L[c] = (g[c].rank(pct=True) - .5).astype(np.float32)
    return L


def wide_cols(W):
    return [c for c in W if c not in META and c[:2] not in ("L_", "M_") and c != "up14" and c not in POS]


if __name__ == "__main__":
    P = Panel(); W = pd.read_parquet(ME / "data/wide.parquet"); cols = wide_cols(W); W = W[cols + list(META)]
    (ME / "data/T").mkdir(exist_ok=True)
    for lo, hi in SL:
        L = slice_(W, lo, hi, cols)
        for H in HS:
            if (ME / f"data/T/{lo}_{hi}_{H}_rff1000.npz").exists():
                continue
            D = chain(Rff(P, L, cols, H, 0, top=9999), LIN, cols)[0]
            D |= {f"rff{l:.0f}": T for l, T in Rff(P, L, cols, H, 3000, seed=7, top=9999).fit(LAM).items()}
            for k, T in D.items():
                log("menu", f"{lo}-{hi} H{H} {k}", pnl(P, T))
                np.savez_compressed(ME / f"data/T/{lo}_{hi}_{H}_{k}.npz", T=T.to_numpy(np.float32))
