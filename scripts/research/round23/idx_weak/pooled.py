"""Nine books, equal money, with and without the flag: pooled daily gain by year, t, against the pooled twins. pooled.py kind ..."""
import sys, pathlib
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; B = ["rescue", "events", "trend", "leaders10", "leaders5", "neural10", "neural3", "vote", "opener"]
def st(r): e = (1 + r).cumprod(); return 100 * (e.iloc[-1] ** (242 / len(r)) - 1), r.mean() / r.std() * 242 ** .5, -100 * (e / np.maximum(e.cummax(), 1) - 1).min()
for k in sys.argv[1:] if __name__ == "__main__" else []:
    Q = {b: pd.read_parquet(ME / f"data/bk_{k}_{b}.parquet")["2021":].fillna(0) for b in B}
    for lab, bs in (("nine", B), ("without Leaders Five", [b for b in B if b != "leaders5"])):
        P = sum(Q[b].reindex(Q["rescue"].index).fillna(0) for b in bs) / len(bs); z0 = st(P["base"]); print(f"== {k}, {lab}: base {z0[0]:.1f}% Sh {z0[1]:.2f} DD {z0[2]:.1f}")
        for c, b in (("20 sell", "base"), ("40 sell", "base"), ("60 no buy", "base"), ("60 sell", "base"), ("120 sell", "base"), ("late5", "base"), ("60 sell2", "base2"), ("live", "base"), ("live+", "live")):
            z, y = st(P[c]), st(P[b]); d = P[c] - P[b]; print(f"  {c:10s} against {b:5s} {z[0] - y[0]:+5.1f}pt dSh {z[1] - y[1]:+.2f} DD {z[2]:.1f} t {d.mean() / d.std() * len(d) ** .5:+.1f} |", " ".join(f"{100 * v:+.1f}" for v in d.groupby(d.index.year).sum()))
        T = [st(P[c]) for c in P if c.startswith("twin")]; a = np.array(T); z = st(P["60 sell"]); print(f"  pooled twins {len(a)}: gain mean {a[:, 0].mean() - z0[0]:+.1f}, best {a[:, 0].max() - z0[0]:+.1f}, Sharpe mean {a[:, 1].mean() - z0[1]:+.2f} best {a[:, 1].max() - z0[1]:+.2f}; books helped {sum(st(Q[b]['60 sell'])[0] > st(Q[b]['base'])[0] for b in bs)} of {len(bs)}")
