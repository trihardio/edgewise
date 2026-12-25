"""Same pieces on the fund and on the future: daily correlation and Sharpe, piece by piece, over the same days."""
import warnings; warnings.filterwarnings("ignore")
import sys, pandas as pd
import shares, lib, nb, system
pairs = sys.argv[1:] or ["NQ"]
fut = pd.read_pickle(shares.R22 / "data/streams.pkl")[0]
for t in pairs:
    q = {k: g - c for k, (g, c) in system.pieces(shares.market(t)).items()}
    for k, s in q.items():
        f = fut[f"{t}.{k}"].reindex(s.index).dropna(); s = s.reindex(f.index)
        print(t, k, "corr", round(s.corr(f), 3), "fund", round(nb.sh(s), 2), "future", round(nb.sh(f), 2), "bp", round(s.mean() * 1e4, 2), round(f.mean() * 1e4, 2), "| fund", lib.by_year(s))
