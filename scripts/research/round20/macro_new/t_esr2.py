"""Export sales: is it price trend again, luck, or timing? And the rolling yearly choice."""
from t_esr import *
b0 = b; px = b.cum; v = b.vol; TR = pd.concat([((px - px.rolling(n).mean()) / v / np.sqrt(n)).clip(-2, 2).stack() for n in (20, 60, 120)], axis=1).mean(axis=1).unstack().reindex(columns=MK)
base = Z["mean of all"].notna(); per = lambda y: [B.sr(y), B.sr(y[:"2004"]), B.sr(y["2005":"2014"]), B.sr(y["2015":]), B.sr(y["2020":])]; go = lambda f, lag=2, k=None: mean(B.single(b, f, lag=lag, k=k), f)
tr = go(TR.where(base)); rows = [["price trend, same markets", *per(tr), 1]]; KEEP = ["sales 13w", "sales 26w", "owed", "sold and shipped, log", "mean of all"]
for s in KEEP: y = go(Z[s]); rows.append([s, *per(y), y.corr(tr)])
res = lambda s: Z[s] - TR * (Z[s].stack().corr(TR.stack()) * Z[s].stack().std() / TR.stack().std()); up = Z["mean of all"].where(np.sign(TR) == np.sign(Z["mean of all"]), 0).where(base); dn = Z["mean of all"].where(np.sign(TR) != np.sign(Z["mean of all"]), 0).where(base)
for n, f in {"mean of all less its trend part": res("mean of all"), "only when trend agrees": up, "only when trend disagrees": dn, "mean of all + trend": (Z["mean of all"] + TR) / 2, "longs only": Z["mean of all"].clip(lower=0), "shorts only": Z["mean of all"].clip(upper=0), "always long": base.astype(float).where(base), "sign": np.sign(Z["mean of all"])}.items(): y = go(f); rows.append([n, *per(y), y.corr(tr)]); B.log("export_sales", n, y)
print("signal to trend, pooled correlation", round(Z["mean of all"].stack().corr(TR.stack()), 2)); print(pd.DataFrame(rows, columns="rule SR 94-04 05-14 15-25 20-25 corrTrend".split()).round(2).to_string(index=False))
y = go(Z["mean of all"]); X = np.c_[tr.reindex(y.index).fillna(0), np.ones(len(y))]; co, *_ = np.linalg.lstsq(X, y.fillna(0), rcond=None); e = y.fillna(0) - X @ co; print("alpha to trend t", round(co[1] / (e.std() / np.sqrt(len(y))), 2), "beta", round(co[0], 2))
print("later by days", {d: round(B.sr(go(Z["mean of all"], lag=2 + d)), 2) for d in (1, 3, 5, 10, 20, 40, 60, 120)}, "| 2x cost", round(B.sr(go(Z["mean of all"], k=2)), 2), "3x", round(B.sr(go(Z["mean of all"], k=3)), 2))
rng = np.random.default_rng(1); f = Z["mean of all"]; g = B.sr(y); q = f["1994-10-14":END]; sh = []; mx = []
for _ in range(200): k = int(rng.integers(300, len(q) - 300)); sh.append(B.sr(go(pd.DataFrame(np.roll(q.to_numpy(), k, axis=0), q.index, q.columns).reindex(days))))
for _ in range(100): p = rng.permutation(len(MK)); mx.append(B.sr(go(pd.DataFrame(f.to_numpy()[:, p], f.index, f.columns))))
print("circular shifts: real", round(g, 2), "median", round(np.median(sh), 2), "95%", round(np.percentile(sh, 95), 2), "max", round(max(sh), 2), "share above", np.mean(np.array(sh) >= g), "| crops shuffled: median", round(np.median(mx), 2), "95%", round(np.percentile(mx, 95), 2))
yy = y.groupby(y.index.year).sum() / (y.std() * 15.87); print("by year in units of yearly vol", yy.round(1).to_dict()); print("no best year", round(B.sr(y[y.index.year != yy.idxmax()]), 2), "years up", int((yy > 0).sum()), "of", len(yy)); print("by month", (y.groupby(y.index.month).mean() / y.std() * 21).round(2).to_dict())
A = pd.DataFrame({s: go(Z[s]) for s in Z if "each other" not in s}); r = {}
for a in range(1998, 2026):
    p = A[:f"{a-1}"]; s = p.mean() / p.std(); t = A[f"{a}":f"{a}"]
    for n, ix in {"best one": s.nlargest(1).index, "best 5": s.nlargest(5).index, "all positive": s[s > 0].index, "all": s.index}.items(): r.setdefault(n, []).append(t[ix].mean(axis=1))
R = pd.DataFrame({k: pd.concat(v) for k, v in r.items()}); print(pd.DataFrame({k: [B.sr(R[k]), B.sr(R[k][:"2004"]), B.sr(R[k]["2005":"2014"]), B.sr(R[k]["2015":])] for k in R}, index="rolling98-25 98-04 05-14 15-25".split()).round(2).to_string())
for k in R: B.log("export_sales", "rolling " + k, R[k])
