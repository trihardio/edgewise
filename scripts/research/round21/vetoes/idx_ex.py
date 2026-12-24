"""Robustness of the Jakarta lists: without the best year, median book, equal-money account of the nine books; writes the return files."""
import pathlib, numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; R = {p.stem[5:]: pd.read_parquet(p) for p in sorted((ME / "data").glob("idxf_*.parquet"))}; B = list(R)
def h(r): e = (1 + r).cumprod(); return np.array((100 * (e.iloc[-1] ** (242 / len(r)) - 1), r.mean() / r.std() * 242 ** .5, 100 * (1 - e / np.maximum(e.cummax(), 1)).max()))
A = {c: pd.concat([R[b][c] for b in B], axis=1).mean(axis=1) for c in R[B[0]].columns}                      # equal money in the nine books, evened out daily
for n in ("mission", "short list", "E+joiners", "rolling"):
    a = "2022" if n == "rolling" else "2021"
    for lab, cut in (("all", None), ("without 2026", 2026), ("without 2025", 2025)):
        g = lambda r: h(r[a:][r[a:].index.year != cut]); d = np.array([g(R[b][f"{n}|1"]) - g(R[b]["base|1"]) for b in B]); x, y, z = g(A["base|1"]), g(A[f"{n}|1"]), g(A[f"{n}|2"]) - g(A["base|2"]); ln = ""
        if f"{n}|r0" in A: q = np.array([g(A[f"{n}|r{k}"]) - x for k in range(60)]); ln = f"twins {q[:, 0].mean():+.1f} (95% {np.percentile(q[:, 0], 95):+.1f}) beats {100 * (q[:, 0] < (y - x)[0]).mean():.0f}%/{100 * (q[:, 1] < (y - x)[1]).mean():.0f}%"
        print(f"{n:10s} {lab:13s} books up {(d[:, 0] > .05).sum()}/9 median {np.median(d[:, 0]):+.1f} | nine in one account {x[0]:.1f}/{x[1]:.2f}/{x[2]:.0f} -> {y[0]:.1f}/{y[1]:.2f}/{y[2]:.0f}, 2x costs {z[0]:+.1f} | {ln}")
y = lambda r: ((1 + r).groupby(r.index.year).prod().sub(1) * 100).round(1).to_dict(); print("base", y(A["base|1"]["2021":])); print("rolling", y(A["rolling|1"]["2022":])); print("mission", y(A["mission|1"]["2021":]))
A["rolling|1"]["2022":"2026-12-21"].rename("ret").rename_axis("date").round(8).to_csv(ME / "returns_idx_nine_books_with_do_not_hold_list.csv"); A["base|1"]["2022":"2026-12-21"].rename("ret").rename_axis("date").round(8).to_csv(ME / "data/base_idx_nine_books.csv")
for b in B: R[b]["rolling|1"]["2022":"2026-12-21"].rename("ret").rename_axis("date").round(8).to_csv(ME / f"data/changed_{b}.csv")
