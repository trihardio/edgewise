"""Market exposure, big winners and spread on the lab's picks at my prices; then the corrected book (blind facts, lab's event filters)."""
import warnings; warnings.filterwarnings("ignore")
from ins_gap import *
sp = duckdb.sql(f"select d,c from '{L}/yh.parquet' where sym='SPY' and d>='2009-01-01' order by d").df().drop_duplicates("d").c.values.astype(float); sr = np.r_[0, sp[1:] / sp[:-1] - 1]; ir = np.r_[0, IC[1:] / IC[:-1] - 1]; mm = yr >= 2013
def alpha(r):
    X = np.c_[np.ones(mm.sum()), sr[mm], ir[mm] - sr[mm]]; b, *_ = np.linalg.lstsq(X, r[mm], rcond=None); e = r[mm] - X @ b; se = np.sqrt(e.var() * np.linalg.inv(X.T @ X)[0, 0]); return f"alpha {b[0] * 25200:.1f}% a year (t {b[0] / se:.2f}), beta SPY {b[1]:.2f}, small-cap tilt {b[2]:.2f}"
m = pd.read_pickle(O / "cmp.pkl"); x = fix(m[m.has], 1); S = {h: x[f"q{h}"].values for h in HOLD}; r = go(x, S); print("lab scores at my prices", st(r), alpha(r)); a = go(x, S, cost="cA"); print("assumed costs", st(a), alpha(a))
lab = pd.read_csv(L.parent / "returns_insider_scorecard_measured_spread.csv"); lr = pd.Series(lab.ret.values, np.array(lab.date.tolist(), "datetime64[D]")).reindex(days).fillna(0).values; print("lab file", st(lr), alpha(lr), "| 2024 on", st(lr, yr >= 2024))
g = []
for h in HOLD:
    for p in (.95, .90):
        for n in (5, 10): q = []; book(x, h, S[h], {y: p for y in range(2009, 2027)}, n, log=q); g += [(k, w * z / 12) for k, _, z, w in q]
G = pd.DataFrame(g, columns=["k", "pnl"]).groupby("k").pnl.sum().sort_values(ascending=False); print("distinct events traded", len(G), "sum of trade P&L", G.sum().round(3), "best 10", G.head(10).sum().round(3), "best 20", G.head(20).sum().round(3)); print([(x.tk[k], str(days[x.ent[k]]), round(v, 3)) for k, v in G.head(6).items()])
for n in (5, 10, 20): print("without the best", n, "events of", len(G), st(go(x, S, block=set(G.index[:n]))))
x["cM"] = x.cM.where(x.hs.notna(), .0005 + np.maximum(x.half, x.hs[x.mc < 3e8].median())); print("dead names charged the small-stock median spread", st(go(x, S)))
