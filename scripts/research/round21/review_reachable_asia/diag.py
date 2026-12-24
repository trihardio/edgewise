"""Attacks on the rebuilt chains: costs, delay, dead names, dividends, jumps, random books, concentration, market exposure. diag.py my|hk|sg [tag]"""
import sys, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore"); from eng import *; from sgload import load_sg
m = sys.argv[1]; tag = "drift"; A = load_sg() if m == "sg" else finish(load_yh(m, {"my": "2000-01-01", "hk": "2007-01-01"}[m])); dt = A["dt"]; T, N = A["cf"].shape; y0 = {"my": 2007, "hk": 2012, "sg": 2003}[m]; yr = dt.year.to_numpy()
Z = pd.read_pickle(D / f"{m}{tag}_S.pkl"); S, U, cost, gate = Z["S"], Z["U"], Z["cost"], Z["gate"]; V = pd.read_parquet(D / f"{m}{tag}_V.parquet"); C, pk = chain(V, y0, 2026, since={"my": 2005, "hk": 2010, "sg": 2001}[m]); pr = np.isfinite(A["c"])
def run(**k):
    """the chain with the same yearly picks, average of ten start days, any change to the book"""
    P = k.pop("sigs", None); AA = k.pop("A", A); cc = k.pop("cost", cost); R = {}
    for v in set(pk.values()):
        s, t, g = v.split(); R[v] = np.mean([book(AA, (P or S)[int(s), t, o], cc, gate=gate if g == "gate" else None, resize=False, **k)[0] for o in range(0, int(s), int(s) // 10)], 0)
    x = pd.Series(0., index=dt)
    for y, v in pk.items(): x[yr == y] = R[v][yr == y]
    return x[yr >= y0]
b = run(); print("base", stat(b)); yy = b.groupby(b.index.year).apply(lambda g: (1 + g).prod()); by = yy.idxmax(); print("without", by, stat(b[b.index.year != by])["cagr"], "| without best two", stat(b[~b.index.year.isin(yy.nlargest(2).index)])["cagr"], "| 2013+", stat(b[b.index.year >= 2013]), "| 2013-24", stat(b[(b.index.year >= 2013) & (b.index.year < 2025)])["cagr"])
for d in (2, 5): print("delay", d, stat(run(delay=d)))
for n, k in ((10, 25), (40, 100)): print("top", n, stat(run(top=n, keep=k)))
print("3x cost", stat(run(mult=3)))
# a switch of version each January costs a trade in the names that differ
sw = sum(pk[y] != pk.get(y - 1, pk[y]) for y in pk); print("version switches", sw)
# what was held, from the book logs
v0 = max(set(pk.values()), key=list(pk.values()).count); s, t, g = v0.split(); H_ = np.zeros((T, N), NF); turn = 0
for o in range(0, int(s), int(s) // 10):
    L = []; _, q = book(A, S[int(s), t, o], cost, gate=gate if g == "gate" else None, resize=False, log=L); turn += q / 10
    for i, j, w in L: H_[i, j] += w / 10
K = yr >= y0; con = H_ * A["ret"]; con[~K] = 0; print("version", v0, "one-way turnover/yr", round(turn / 2 / (K.sum() / 250), 2), "names held a day", int((H_[K] > 0).sum(1).mean()))
dy = A["dv"] if m == "sg" else np.where(A["xd"], np.nan_to_num(A["div"]) / np.vstack([A["cf"][:1], A["cf"][:-1]]), 0); e = (H_ > 0) & A["xd"] & pr & K[:, None]
print("dividends add a year %", round(100 * float((H_ * dy)[K].sum() / (K.sum() / 250)), 2), "| on held ex-days: mean dividend %", round(100 * dy[e].mean(), 2), "mean price move %", round(100 * (A["ret"] - dy)[e].mean(), 2), "n", int(e.sum()))
if m != "sg":
    B = dict(A); B["ret"] = (A["ret"] - dy).astype(NF); print("price only", stat(run(A=B))["cagr"])
    B["ret"] = (A["ret"] - .1 * dy).astype(NF); print("10% dividend tax on all", stat(run(A=B))["cagr"])
B = dict(A); B["ret"] = np.where(A["ret"] > .25, 0, A["ret"]).astype(NF); print("every daily gain over 25% set to zero", stat(run(A=B))["cagr"]); B["ret"] = np.clip(A["ret"], -.15, .15); print("days clipped at 15%", stat(run(A=B))["cagr"])
nm = pd.Series(con.sum(0), A["names"]).sort_values(ascending=False); print("sum of contributions", round(float(nm.sum()), 2), "top 10 names", round(float(nm[:10].sum()), 2), "names", int((nm != 0).sum()), nm[:6].round(3).to_dict())
i, j = np.unravel_index(np.argsort(-con, axis=None)[:200], con.shape); print("largest days", [(A["names"][b_], str(dt[a])[:10], round(float(A["ret"][a, b_]), 2)) for a, b_ in list(zip(i, j))[:8]])
if m == "sg": dn = [x for x in A["downs"]]; print("unmarked falls over 40%", len(dn))
last = T - 1 - pr[::-1].argmax(0); print("held at their last print", [(A["names"][q], str(dt[last[q]])[:10], round(float(H_[last[q], q]), 4)) for q in np.nonzero(last < T - 30)[0] if last[q] >= 0 and H_[last[q], q] > 0][:14], "n", sum(H_[last[q], q] > 0 for q in np.nonzero(last < T - 30)[0]))
E2 = A.get("end", np.full(N, T + 9)).copy(); q = np.nonzero((last < T - 30))[0]
B = dict(A); r = A["ret"].copy()
if m != "sg": E2[q] = last[q] + 1
r[np.minimum(E2[q], T - 1), q] = -1; B["ret"] = r; B["end"] = E2; print("every ended name to zero", stat(run(A=B)))
hp = np.where(H_[K] > 0, np.nan_to_num((cost[0] if m == "sg" else cost)[K]), np.nan); print("mean cost a side of held names %", round(100 * float(np.nanmean(hp)), 2), "| share of day value for a 20,000 order, median and 90th %", np.round(100 * np.nanpercentile(2e4 / (np.where(H_[K] > 0, (rsum(A["val"], 60) / 60)[K], np.nan)), [50, 90]), 1))
# random books: same days, versions, gate and costs, random score
rng = np.random.default_rng(7); G = []
for _ in range(12):
    q = {k: [(d, rng.permutation(np.nonzero(U[d])[0])) for d, _ in v] for k, v in S.items() if k[2] == 0 or k[2] == k[0] // 2}; R = {}
    for v in set(pk.values()):
        s, t, g = v.split(); s = int(s); R[v] = np.mean([book(A, q[s, t, o], cost, gate=gate if g == "gate" else None, resize=False)[0] for o in (0, s // 2)], 0)
    x = pd.Series(0., index=dt)
    for y, v in pk.items(): x[yr == y] = R[v][yr == y]
    G.append(stat(x[yr >= y0])["cagr"])
print("random books mean", round(np.mean(G), 1), "best", max(G))
def ols(y, X): X = np.column_stack([np.ones(len(y)), X]); be, *_ = np.linalg.lstsq(X, y, rcond=None); e = y - X @ be; se = np.sqrt(np.diag(np.linalg.inv(X.T @ X)) * e.var()); return be, be / se
M = lambda s: (1 + s).resample("ME").prod() - 1
l = pd.Series(Z["lst"], index=dt)[yr >= y0]; be, tt = ols(M(b).to_numpy(), M(l).to_numpy()); print("against the whole list (monthly): beta", round(be[1], 2), "alpha a year %", round(1200 * be[0], 1), "t", round(tt[0], 1), "list", stat(l))
