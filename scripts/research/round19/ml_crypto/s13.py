"""Stage 13: is the mid-size slice (rank 61-150, ridge mix, no positioning facts) a plateau or a lucky cell? Every cell printed."""
from sdf import *
P = Panel(); W = pd.read_parquet(ME / "data/wide.parquet")
cols = [c for c in W if c not in META and c[:2] not in ("L_", "M_") and c != "up14" and c not in POS]
W = W[cols + list(META)]
m = pd.read_csv(ME.parent / "flowbook/returns_flow_machine.csv", index_col=0, parse_dates=True).ret
m.index = pd.DatetimeIndex(m.index).tz_localize("UTC") if m.index.tz is None else m.index
def al(x):
    x = x["2022":]; b = m.reindex(x.index).fillna(0); e = x - x.cov(b) / b.var() * b
    return f"c{x.corr(b):.2f} a{e.mean() / e.std() * len(e) ** .5:.1f}"
K = ["mean", "soft2", "ridge3", "ridge10", "ridge30"]; X = {}
for lo, hi in ((0, 100), (0, 150), (20, 100), (40, 120), (40, 150), (60, 150), (60, 200), (80, 200)):
    L = W[(W["rank"] > lo) & (W["rank"] <= hi)].reset_index(drop=True); g = L.groupby("d")
    for c in cols:
        L[c] = (g[c].rank(pct=True) - .5).astype(np.float32)
    for H in (7, 14, 28):
        T, B = chain(Rff(P, L, cols, H, 0, top=9999), K, cols)
        for k, Y in T.items():
            x = pnl(P, Y); X[lo, hi, H, k] = x; log("s13", f"{lo}-{hi} H{H} {k} {al(x)}", x)
            Y.astype(np.float32).to_parquet(ME / f"data/T13_{lo}_{hi}_{H}_{k}.parquet") if (lo, hi) in ((60, 150), (40, 150), (0, 150)) else None
pd.to_pickle(X, ME / "data/X13.pkl")
s = pd.Series({k: stat(v["2022":])["sr"] for k, v in X.items()}); s.index.names = ["lo", "hi", "H", "k"]
print(s.unstack("k").round(2).to_string()); print("median", s.median(), "share>1", (s > 1).mean())
