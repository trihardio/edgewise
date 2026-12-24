"""Real resimulation of the nine books (slots refilled by the next name): mean change over the books against the 100 matched random flag sets, draw by draw."""
import pathlib, numpy as np, pandas as pd
from idx_books import st
ME = pathlib.Path(__file__).resolve().parent; B = [p.stem[5:] for p in sorted((ME / "data").glob("idxb_*.parquet"))]; R = {b: pd.read_parquet(ME / f"data/idxb_{b}.parquet") for b in B}; Q = {b: pd.read_parquet(ME / f"data/idxp_{b}.parquet") for b in B if (ME / f"data/idxp_{b}.parquet").exists()}
g = lambda r: (lambda z: (z["cagr"], z["sh"], z["dd"]))(st(r)); base = {b: g(R[b].base) for b in B}
for c in R[B[0]].columns[1:]:
    d = np.array([np.subtract(g(R[b][c]), base[b]) for b in B]); ln = f"{c:26s} d_cagr {d[:, 0].mean():+.1f} d_sh {d[:, 1].mean():+.2f} d_dd {d[:, 2].mean():+.1f} books up {(d[:, 0] > 0.05).sum()}/{(abs(d[:, 0]) > .05).sum()}"
    if f"{c}|0" in Q[B[0]]:
        Z = np.array([np.mean([np.subtract(g(Q[b][f"{c}|{k}"].astype(float)), base[b]) for b in Q], 0) for k in range(100)]); ln += f" | random {Z[:, 0].mean():+.1f} (95% {np.percentile(Z[:, 0], 95):+.1f}) beats {100 * (Z[:, 0] < d[:, 0].mean()).mean():.0f}% / Sharpe {100 * (Z[:, 1] < d[:, 1].mean()).mean():.0f}%"
    print(ln)
