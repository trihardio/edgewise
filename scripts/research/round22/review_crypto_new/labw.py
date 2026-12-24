"""Recompute the lab's own weights with its functions (read only) and compare coin by coin with mine on the worst days."""
import sys; from pathlib import Path; sys.dont_write_bytecode = True
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / "crypto_new")]
import numpy as np, pandas as pd
import g3, g5, base as LB
from g2 import P, U as LU_
A = {**{f"g3_{k}": v for k, v in g3.F.items()}, **{f"g5_{k}": v for k, v in g5.F.items()}}
pk = {2024: ['g3_daysgn14|-1', 'g5_lsr_chg3|-1', 'g5_longusers_chg3|-1', 'g5_oiuser_chg14|-1', 'g3_daysgn21|-1', 'g5_longusers_chg7|-1', 'g5_oiuser_chg30|-1', 'g3_daysgn7|-1', 'g5_oiuser_chg7|-1', 'g3_zsum60|1'],
      2025: ['g5_oi_per_vol|1', 'g5_oi_per_user|1', 'g3_oi60|1', 'g3_oi30|1', 'g3_oi45|1', 'g3_oi7|1', 'g3_oi21|1', 'g5_shortusers_chg14|1', 'g5_lsr_chg30|-1', 'g3_oi14|1'],
      2026: ['g5_oi_per_vol|1', 'g3_oi7|1', 'g3_oi30|1', 'g3_oi60|1', 'g3_oi45|1', 'g3_share7|1', 'g3_oi21|1', 'g3_oi14|1', 'g3_oi3|1', 'g5_oi_per_user|1']}
W = np.zeros(P.o.shape)
for y, p in pk.items():
    t = P.idx.year == y; W[t] = (sum(LB.sleeves(int(k.split("|")[1]) * A[k.split("|")[0]], LU_, 14) for k in p) / 10)[t]
n, g, tn = LB.book(P, W); t0 = P.idx >= "2024-01-01"; r = pd.Series(n, P.idx)[t0]; lab = pd.read_csv(H.parent / "crypto_new/returns_gate_crowd_strict.csv", index_col=0, parse_dates=True).ret
print("lab weights reproduce its csv: max diff", (r - lab).abs().max()); np.savez(H / "data/labW.npz", W=W.astype("float32"), idx=P.idx.strftime("%Y-%m-%d").values.astype("U10"), cols=np.array(P.cols))
import exact as E
lp = {y: [("+" if k.endswith("|1") else "-") + k.split("|")[0][3:] for k in p] for y, p in pk.items()}
Fz = E.pool118(); M = pd.DataFrame(E.weights(Fz, E.uni(), lp), E.idx, E.cols); Lw = pd.DataFrame(W, P.idx, P.cols)
for d in ("2026-10-01", "2026-10-26", "2025-10-24"):
    a, b = Lw.loc[d], M.loc[d]; x = pd.DataFrame(dict(lab=a, mine=b)).fillna(0); x["ret"] = pd.Series(E.ret[E.idx.get_loc(pd.Timestamp(d))], E.cols); x["dc"] = (x.lab - x.mine) * x.ret * 100; print(d, "sum|dw|", (x.lab - x.mine).abs().sum().round(3)); print(x.reindex(x.dc.abs().sort_values(ascending=False).index[:4]).round(4).to_string())
# facts differ?
for k in ("oi30", "daysgn14", "share7"):
    a = pd.DataFrame(A["g3_" + k], P.idx, P.cols); b = pd.DataFrame(Fz[k], E.idx, E.cols); d = "2026-10-01"; x = pd.concat([a.loc[d], b.loc[d]], axis=1).dropna(); print(k, len(x), "spearman", x.corr("spearman").iloc[0, 1].round(4), "nan mismatch", int((a.loc[d].isna() != b.loc[d].reindex(a.columns).isna()).sum()))
