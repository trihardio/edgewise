"""The read the lab skipped: its own yearly choice (2026 picks) over December 1-21, using its code read-only. Nothing is written to its folder."""
import sys, pathlib
L = "./scripts/research/round19/ml_crypto/"; sys.path.insert(0, L)
from dec import *
C = pd.read_parquet(ME / "data/cells.parquet"); p = C["2021-07-15":"2025-12-30"]; pk = list((p.mean() / p.std()).nlargest(20).index)
P = PX(); u = P.uni(300, 1e6) & P.taker.rolling(7, min_periods=5).mean().notna() & P.vol.notna(); ii, jj = np.where(u.to_numpy()); F = feats.facts(P)
import pyarrow.parquet as pq
cols = wide_cols(pq.read_schema(ME / "data/wide.parquet").names); D = {"d": ii.astype(np.int16), "s": jj.astype(np.int16)}
for k in cols: D[k] = (F.pop(k).replace([np.inf, -np.inf], np.nan).where(u).rank(axis=1, pct=True) - .5).to_numpy(np.float32)[ii, jj]
del F; D["rank"], D["vol"] = P.rank.to_numpy(np.float32)[ii, jj], P.vol.to_numpy(np.float32)[ii, jj]; W = pd.DataFrame(D); W["y1"] = 0.
T = 0
for lo, hi in SL:
    S = slice_(W, lo, hi, cols)
    for H in HS:
        q = [k for k in pk if k.startswith(f"{lo}_{hi}_{H}_")]
        if not q: continue
        c = {}
        if any("rff" not in k for k in q): c |= chain(Rff(P, S, cols, H, 0, top=9999), LIN, cols, start="2026-07-01")[0]
        if any("rff" in k for k in q): c |= {f"rff{l:.0f}": t for l, t in Rff(P, S, cols, H, 3000, seed=7, top=9999).fit(LAM, start="2026-07-01").items()}
        T = T + sum(c[k.split("_")[3]] for k in q)
T = T / 20; old = pd.read_parquet(ME / "data/T_choose.parquet"); print("picks", pk[:4], "gap to saved targets 20 Nov", float((T.loc["2026-11-20"] - old.loc["2026-11-20"]).abs().max()))
g = old.abs().sum(axis=1)["2022":].mean(); x = pnl(P, T / g)["2026-12-01":]; x.to_csv("lab_chooser_december.csv")
print(f"lab yearly choice, gross 1, Dec 1-21: {((1+x).prod()-1)*100:+.2f}% worst day {x.min()*100:.2f}% up {(x>0).sum()}/21")
