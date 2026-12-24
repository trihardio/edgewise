"""Mean over the nine books of the final lists, against the same draw of random twins in every book; by year."""
import pathlib, numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; R = {p.stem[5:]: pd.read_parquet(p) for p in sorted((ME / "data").glob("idxf_*.parquet"))}; B = list(R); yrs = lambda r: ((1 + r).groupby(r.index.year).prod() - 1) * 100
def h(r, a): r = r[a:]; e = (1 + r).cumprod(); return np.array((100 * (e.iloc[-1] ** (242 / len(r)) - 1), r.mean() / r.std() * 242 ** .5, -100 * (e / np.maximum(e.cummax(), 1) - 1).min()))
for n in ("mission", "E+joiners", "short list", "rolling"):
    a = "2022" if n == "rolling" else "2021"; dd = lambda c: np.array([h(R[b][f"{n}|{c}"], a) - h(R[b][f"base|{c}"], a) for b in B]); d, d2 = dd(1), dd(2)
    ln = f"{n:11s} d_cagr {d[:, 0].mean():+.1f} d_sh {d[:, 1].mean():+.2f} d_dd {d[:, 2].mean():+.1f} up {(d[:, 0] > .05).sum()}/9 | 2x costs {d2[:, 0].mean():+.1f} up {(d2[:, 0] > .05).sum()}/9"
    if f"{n}|r0" in R[B[0]]: Z = np.array([np.mean([h(R[b][f"{n}|r{k}"], a) - h(R[b]["base|1"], a) for b in B], 0) for k in range(60)]); ln += f" | random {Z[:, 0].mean():+.1f} (95% {np.percentile(Z[:, 0], 95):+.1f}) beats {100 * (Z[:, 0] < d[:, 0].mean()).mean():.0f}% / Sharpe {100 * (Z[:, 1] < d[:, 1].mean()).mean():.0f}%"
    m = pd.DataFrame({b: R[b][f"{n}|1"] - R[b]["base|1"] for b in B}).fillna(0)[a:].mean(axis=1)
    print(ln, f"| daily t {m.mean() / m.std() * len(m) ** .5:+.1f} | by year", " ".join(f"{100 * v:+.1f}" for v in m.groupby(m.index.year).sum())); print("   ", {b: f"{x[0]:+.1f}/{x[1]:+.2f}/{x[2]:+.0f}" for b, x in zip(B, d)})
