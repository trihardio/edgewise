"""Cleaned taker buying: rolling choice, average of versions, luck (cleaned of other coins' moves), start of the gain by year, without the best coins, and what it adds to the plan."""
from c import *
X = pd.read_parquet(D / "f1.parquet"); V = [c for c in X if "|" not in c]; b, b2 = X["as it is"], X["as it is|2x"]; g = lambda x, y=None: (lambda y: x * y.std() / x.std() - y)((b if y is None else y).reindex(x.index)); s22 = slice("2022", None)
def rp(nm, x, x2=None): x = x[s22]; e = g(x); print(f"{nm:34s} {st(x)['cagr']:.1f}% Sh {st(x)['sh']:.2f} dd {st(x)['dd']:.1f} | gain {e.mean()*36500:+.1f} t {tst(e):.1f} | " + " ".join(f"{k%100}:{100*v.sum():+.1f}" for k, v in e.groupby(e.index.year)) + ("" if x2 is None else f" | 2x {g(x2[s22], b2).mean()*36500:+.1f}"), flush=True)
rp("as it is", b)
for v in ("same window", "moves", "moves 3-28"): rp(v, X[v], X[v + "|2x"])
for pool in (V, ["as it is", "same window", "moves", "moves 3-28"]):
    o, o2, pk = [], [], []
    for y in range(2022, 2027): h = X.loc["2020-12":f"{y-1}-12-30", pool]; k = (h.mean() / h.std()).idxmax(); pk.append(k); o.append(X.loc[str(y), k]); o2.append(X.loc[str(y), k + "|2x"])
    rp(f"January choice of {len(pool)}", pd.concat(o), pd.concat(o2)); print("    ", pk); rp(f"mean of {len(pool)}", X[pool].mean(axis=1))
