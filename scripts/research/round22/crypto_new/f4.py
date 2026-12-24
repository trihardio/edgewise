"""The honest search: every Gate fact ever looked at, in both directions, picked each January by past Sharpe only. Also the final rolling returns of the Gate Crowd Book."""
import g3, g5
from g2 import *
from f1 import rep
m = P.idx >= pd.Timestamp("2023-11-01"); ix = P.idx[m]; A = {**{f"g3_{k}": v for k, v in g3.F.items()}, **{f"g5_{k}": v for k, v in g5.F.items()}}; R, R2 = {}, {}
for k, F in A.items():
    for sg in (1, -1): n1, g, _ = book(P, sleeves(sg * F, U, 14)); R[f"{k}|{sg}"] = n1[m]; R2[f"{k}|{sg}"] = (2 * n1 - g)[m]
R, R2 = pd.DataFrame(R, ix), pd.DataFrame(R2, ix); print("facts x directions", R.shape[1])
for top in (1, 5, 10, 20):
    c, c2, pk = [], [], []
    for y in (2024, 2025, 2026):
        p = R[R.index.year < y].apply(lambda v: st(v)["sh"] if len(v) > 50 else v.mean()).nlargest(top).index; pk.append([q.replace("g3_", "").replace("g5_", "") for q in p[:6]]); c.append(R[R.index.year == y][p].mean(axis=1)); c2.append(R2[R2.index.year == y][p].mean(axis=1))
    r = pd.concat(c); rep(r, f"any fact, best {top}"); rep(pd.concat(c2), "  2x costs"); print(pk) if top == 10 else 0
    if top == 10: r.rename("ret").rename_axis("date").to_csv(D / "tmp_gate_machine.csv")
G = pd.read_parquet(D / "grid_gate.parquet").astype(float); c = [G[G.index.year == y][G[G.index.year < y].apply(lambda v: st(v)["sh"] if len(v) > 50 else v.mean()).nlargest(30).index].mean(axis=1) for y in (2024, 2025, 2026)]; r = pd.concat(c); r.rename("ret").rename_axis("date").to_csv(HERE / "returns_gate_crowd.csv"); rep(r, "Gate Crowd Book, best 30")
