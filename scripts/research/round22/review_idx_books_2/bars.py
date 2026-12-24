"""The names that earned most, from 2025: does the table's daily return and open equal the exchange's own file?"""
import pathlib
import numpy as np, pandas as pd
ROOT = pathlib.Path(__file__).resolve().parents[4]; NEW = ROOT / "scripts/research/round22/idx_dead/data/mirror/new/scripts/research/round20/review_idx_improve/data/panel.npz"
q = pd.read_parquet(ROOT / "data/cache/brief/idx_official.parquet", columns=["date", "code", "prev", "open", "close", "volume"]); q["date"] = pd.to_datetime(q.date)
z = np.load(NEW); d = pd.DatetimeIndex(z["days"]); nm = [str(x) for x in z["names"]]; C, O = z["C"], z["O"]
for c in ("DMMX", "KREN", "NICL", "ARNA", "SRAJ", "BHAT", "PIPA", "RMKE", "SMDM"):
    g = q[(q.code == c) & (q.volume > 0) & (q.date >= "2025-01-01")].set_index("date").sort_index(); j = nm.index(c); i = d.get_indexer(g.index); g, i = g[i >= 0], i[i >= 0]
    a = pd.Series(C[i, j].astype("float64")).pct_change().to_numpy(); b = (g.close / g.prev - 1).to_numpy(); m = np.isfinite(a) & np.isfinite(b); op = g.open.to_numpy(); w = op > 0; o = O[i, j] / C[i, j] * g.close.to_numpy()
    print(c, "days", int(m.sum()), "| return off by over 0.2%:", int((abs(a - b)[m] > .002).sum()), "| open off by over 0.2%:", int((abs(o[w] / op[w] - 1) > .002).sum()), "of", int(w.sum()), f"| table's 2025-26 return {100 * (C[i[-1], j] / C[i[0], j] - 1):.0f}%, exchange's {100 * (np.prod(1 + b[1:]) - 1):.0f}%")
