"""Which repaired names the fixed ten-stock Leaders rule traded before 2020, with the largest wins and losses, and the price path of the big ones (is the source right?)."""
import sys, pathlib; D = pathlib.Path("scripts/research/round22/idx_dead/data").resolve(); sys.dont_write_bytecode = True; sys.path.insert(0, str(D / "mirror/new/scripts/research/round19/review_idx52w"))
import numpy as np, pandas as pd, mysim as s
need = set(pd.read_parquet(D / "need.parquet").index); T = []; r = s.run(trades=T); print("new, fixed ten", s.stat(r), s.years(r)); r = s.run(excl=np.tile(np.isin(s.names, list(need)), (s.nd, 1))); print("new table, repaired names banned", s.stat(r), s.years(r))
t = pd.DataFrame(T, columns="buy sell code ret pnl w".split()); t["rep"] = t.code.isin(need); q = t[t.buy < "2020-01-01"]; print("trades before 2020", len(q), "in repaired names", int(q.rep.sum()), "average result repaired", round(100 * q[q.rep].ret.mean(), 1), "others", round(100 * q[~q.rep].ret.mean(), 1), "| median", round(100 * q[q.rep].ret.median(), 1), round(100 * q[~q.rep].ret.median(), 1), "| worst", round(q[q.rep].ret.min(), 2), round(q[~q.rep].ret.min(), 2), "| lost over 40%", int((q[q.rep].ret < -.4).sum()), int((q[~q.rep].ret < -.4).sum()))
z = q[q.rep].sort_values("ret"); print(pd.concat([z.head(8), z.tail(12)]).round(2).to_string())
t.to_parquet(D / "out/leaders_trades_new.parquet")
