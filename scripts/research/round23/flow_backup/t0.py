"""Gate scores saved once: the three clean facts, and the strict score (ten of 118 facts chosen each half year or January by their past Sharpe on the top 100). Rows are fill days."""
from c import *
sys.path.insert(0, str(CN)); import g3, g5
from g2 import *
from f3 import facts, sig
import base as B
OUT = Path(__file__).resolve().parent / "data"; A = {**{f"g3_{k}": v for k, v in g3.F.items()}, **{f"g5_{k}": v for k, v in g5.F.items()}}; m = P.idx >= pd.Timestamp("2023-11-01"); U1, U2, U9 = P.uni(100), P.uni(200), P.uni(200) & ~P.uni(100); s14 = sig(14); o = {}
R = pd.DataFrame({f"{k}|{sg}": B.book(P, sleeves(sg * F_, U1, 14))[0][m] for k, F_ in A.items() for sg in (1, -1)}, P.idx[m])
def strict(cuts, u):
    S = np.full(P.o.shape, np.nan, np.float32); W = np.zeros(P.o.shape, np.float32)
    for a, b in zip(cuts, [*cuts[1:], pd.Timestamp("2027-01-01")]):
        q = R[R.index < a]; p = list(q.apply(lambda v: B.st(v)["sh"] if len(v) > 50 else v.mean()).nlargest(10).index); t = (P.idx >= a) & (P.idx < b); print(a.date(), p[:10])
        S[t] = np.where(u, sum(np.nan_to_num(z(int(k.split("|")[1]) * A[k.split("|")[0]], u)) for k in p) / 10, np.nan)[t]; W[t] = (sum(sleeves(int(k.split("|")[1]) * A[k.split("|")[0]], u, 14) for k in p) / 10)[t]
    return S, W
J = pd.to_datetime(["2024-01-01", "2025-01-01", "2026-01-01"]); H_ = pd.to_datetime(["2024-01-01", "2024-07-01", "2025-01-01", "2025-07-01", "2026-01-01", "2026-07-01"])
for n, u in (("100", U1), ("200", U2), ("101", U9)):
    o[f"S_J_{n}"], o[f"W_J_{n}"] = strict(J, u)
    X = facts(u)
    for k in ("forced", "per_head", "fade_crowd"): o[f"{k}_{n}"] = np.where(u & ~np.isnan(s14), X[k], np.nan).astype(np.float32)
o["S_H_200"], o["W_H_200"] = strict(H_, U2); np.savez_compressed(OUT / "gate.npz", idx=P.idx.values.astype("datetime64[D]").astype(str), cols=np.array(P.cols), **o); R.astype("float32").to_parquet(OUT / "gate_R.parquet")
for n in ("100", "101"): y = pd.Series(B.book(P, o[f"W_J_{n}"].astype(float))[0], P.idx)["2024":]; line("strict " + n, y)
