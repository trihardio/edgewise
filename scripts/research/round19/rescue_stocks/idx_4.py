"""Rolling yearly choice over the grid: each January pick by earlier years only (score s), trade the next year; top-1 and mean of top-K."""
from idx_book import *
R = pd.read_parquet(HERE / "data/idx_grid.parquet"); keys = [c.split("|") for c in R.columns]; Y = R.index.year
def chain(cols, K=1, look=None, score="sh", y0=2008):
    A = R[cols]; out, pick = [], {}
    for y in range(y0, 2027):
        h = A[(Y < y) & (Y >= (y - look if look else 0))]; mu, sd = h.mean() * 245, h.std() * 245 ** .5
        s = mu / sd if score == "sh" else (mu - .5 * sd ** 2) if score == "cagr" else mu / (1 - (1 + h).cumprod() / (1 + h).cumprod().cummax()).max()
        top = s.nlargest(K).index; pick[y] = top[0]; out.append(A.loc[Y == y, list(top)].mean(axis=1))
    return pd.concat(out), pick
fams = {"every config": [c for c, k in zip(R.columns, keys) if k[0] != "RND"], "bad rules only": [c for c, k in zip(R.columns, keys) if k[0] in ("bad", "pull")], "bad, bull gate": [c for c, k in zip(R.columns, keys) if k[0] in ("bad", "pull") and k[4] == "bull"], "random entries": [c for c, k in zip(R.columns, keys) if k[0] == "RND"]}
for n, cols in fams.items():
    for K in (1, 10):
        for sc in ("sh", "cagr", "calmar"):
            r, p = chain(cols, K, None, sc); s = st(r); print(f"{n:16s} K{K:2d} {sc:6s} {s['cagr']:5.1f}% sh {s['sh']:.2f} dd {s['dd']:.0f}", yr(r) if K == 10 or sc == "sh" else "")
r, p = chain(fams["every config"]); print(p)
x = B = None; X = pd.Series(np.load(HERE / "data/idx.npz")["X"], R.index).pct_change()["2008":]; print("IHSG", st(X), yr(X))
