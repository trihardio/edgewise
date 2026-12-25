"""Pooled reading of data/ey_*.parquet."""
import pathlib, numpy as np, pandas as pd
from eyflag import VERS
from pooled import st, B, ME
def show(n, a, b, y0="2021"): a, b = a[y0:], b[y0:]; z, y = st(a), st(b); d = a - b; print(f"  {n:30s} {y[0]:5.1f} to {z[0]:5.1f} ({z[0] - y[0]:+.1f}) Sh {y[1]:.2f} to {z[1]:.2f} fall {y[2]:.1f} to {z[2]:.1f} t {d.mean() / d.std() * len(d) ** .5:+.1f} |", " ".join(f"{100 * v:+.1f}" for v in d.groupby(d.index.year).sum()))
Q = {b: pd.read_parquet(ME / f"data/ey_{b}.parquet")["2021":].fillna(0) for b in B}
for b in B: show(b, Q[b]["vote"], Q[b]["base"])
for lab, bs in (("nine", B), ("eight, without Leaders Five", [b for b in B if b != "leaders5"])):
    P = sum(Q[b].reindex(Q["rescue"].index).fillna(0) for b in bs) / len(bs); print("==", lab)
    for n, a, c in (("vote of 15", "vote", "base"), ("no new purchase only", "vote no buy", "base"), ("three sessions late", "vote late", "base"), ("2x costs", "vote2", "base2"), ("on top of the live list", "live+vote", "live"), ("on top, 2x costs", "live+vote2", "live2")): show(n, P[a], P[c])
    k = [f"{q}|{n}" for q, n in VERS]; print("  each version, points a year:", {c: round(st(P[c])[0] - st(P["base"])[0], 1) for c in k}); D = P[k].sub(P["base"], axis=0); ch = pd.concat([P[(D[:str(y - 1)].mean() / D[:str(y - 1)].std()).idxmax()][str(y)] for y in range(2022, 2027)]); print("  picks", {y: (D[:str(y - 1)].mean() / D[:str(y - 1)].std()).idxmax() for y in range(2022, 2027)}); show("picked each January, from 2022", ch, P["base"], "2022"); show("vote, from 2022", P["vote"], P["base"], "2022")
    a = np.array([st(P[c]) for c in P if c.startswith("twin")]); z, y = st(P["vote"]), st(P["base"]); print(f"  twins {len(a)}: gain mean {a[:, 0].mean() - y[0]:+.1f} sd {a[:, 0].std():.1f} best {a[:, 0].max() - y[0]:+.1f}, Sharpe mean {a[:, 1].mean() - y[1]:+.2f} best {a[:, 1].max() - y[1]:+.2f}; vote beats {100 * (a[:, 0] < z[0]).mean():.0f}% on return, {100 * (a[:, 1] < z[1]).mean():.0f}% on Sharpe")
