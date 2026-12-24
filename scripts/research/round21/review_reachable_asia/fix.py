"""Corrected books (wider spread, version switches charged, HK dividend tax), fair random books, first learning year, other universe floors. fix.py my|hk|sg"""
import sys, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore"); from eng import *; from sgload import load_sg
m = sys.argv[1]; A = load_sg() if m == "sg" else finish(load_yh(m, {"my": "2000-01-01", "hk": "2007-01-01"}[m])); dt = A["dt"]; T, N = A["cf"].shape; yr = dt.year.to_numpy(); L0, y0 = {"my": (2005, 2007), "hk": (2010, 2012), "sg": (2001, 2003)}[m]
Z = pd.read_pickle(D / f"{m}drift_S.pkl"); S, U, cost, gate = Z["S"], Z["U"], Z["cost"], Z["gate"]; VS = [f"{s} {t} {g}" for s in (20, 40) for t in ("rank", "ret") for g in ("always", "gate")]
def allv(A, cost, S, offs=10, **k):
    R = {}
    for v in VS:
        s, t, g = v.split(); s = int(s); R[v] = np.mean([book(A, S[s, t, o], cost, gate=gate if g == "gate" else None, resize=False, **k)[0] for o in range(0, s, s // offs)], 0)
    return pd.DataFrame(R, index=dt)[yr >= L0]
def sw(C, pk, c1):  # leaving one version for another in January: sell and buy the two-thirds that differ
    C = C.copy()
    for y in pk:
        if pk[y] != pk.get(y - 1, pk[y]): C.iloc[np.argmax(C.index.year == y)] -= 2 * .67 * c1
    return C
V = pd.read_parquet(D / f"{m}drift_V.parquet"); print("first learning year", {a: (stat(chain(V, a + 2, 2026, since=a)[0])["cagr"], stat(chain(V, a + 2, 2026, since=a)[0])["dd"]) for a in range(L0, L0 + 6)})
if m == "sg":
    C1, p1 = chain(V, y0, 2026, since=2001); C2, p2 = chain(V, y0, 2026, since=2002); F = (sw(C1, p1, .006) + sw(C2, p2, .006)) / 2; b2 = None
else:
    fee, half = {"my": (.0035, .0045), "hk": (.0029, .0045)}[m]; hc = np.maximum(cost, fee + half).astype(NF); B = dict(A)
    if m == "hk": dy = np.where(A["xd"], np.nan_to_num(A["div"]) / np.vstack([A["cf"][:1], A["cf"][:-1]]), 0); B["ret"] = (A["ret"] - .1 * dy).astype(NF)
    V1 = allv(B, hc, S); C, pk = chain(V1, y0, 2026, since=L0); F = sw(C, pk, .008); print("half spread at least 0.45%: versions", {k: stat(V1.loc[V1.index.year >= y0, k])["cagr"] for k in V1}); print("no yearly choice, mean of eight", stat(V1[V1.index.year >= y0].mean(axis=1)))
    V2 = allv(B, hc, S, mult=2); print("2x of the corrected cost", stat(pd.concat([V2.loc[V2.index.year == y, v] for y, v in pk.items()])))
print("CORRECTED", stat(F)); print(byyear(F)); by = F.groupby(F.index.year).apply(lambda g: (1 + g).prod()).idxmax(); print("without", by, stat(F[F.index.year != by])["cagr"]); F.rename("ret").rename_axis("date").to_csv(H / f"returns_{m}_quality_corrected.csv")
# fair random books: a score fixed for a year, so turnover is as low as the real book's
V = pd.read_parquet(D / f"{m}drift_V.parquet"); _, pk = chain(V, y0, 2026, since=L0); rng = np.random.default_rng(3); G, tn = [], []
for _ in range(25):
    sc = rng.random((2030, N)); q = {}; x = pd.Series(0., index=dt)
    for v in set(pk.values()):
        s, t, g = v.split(); s = int(s); R = []
        for o in (0, s // 2):
            sig = [(d, (lambda j: j[np.argsort(-sc[yr[d], j])])(np.nonzero(U[d])[0])) for d, _ in S[s, t, o]]; r, tt = book(A, sig, cost, gate=gate if g == "gate" else None, resize=False); R.append(r); tn.append(tt / 2 / len(r) * 250)
        for y, w in pk.items():
            if w == v: x[yr == y] = np.mean(R, 0)[yr == y]
    G.append(stat(x[yr >= y0])["cagr"])
print("random, score fixed for a year: mean", round(np.mean(G), 1), "best", max(G), "turnover", round(np.mean(tn), 2))
# other floors
raw = ff(A["raw"]); pr = np.isfinite(A["c"])
for fl in {"my": (1e5, 1e6), "hk": (5e6, 2e7), "sg": (3e4, 3e5)}[m]:
    U2 = (rsum(pr, 60) > 51) & (rsum(A["val"], 60) / 60 > fl) & pr & (raw >= {"my": .1, "hk": 0, "sg": .05}[m])
    if m == "hk":
        h = pd.read_parquet(LAB / "hkbb.parquet"); h = h[h.type.astype(str).str.contains("ORD|H SH")]; f = pd.to_datetime(h.file).groupby([str(int(float(x))).zfill(4) for x in h.code]).min(); U2 &= dt.to_numpy()[:, None] > np.array([np.datetime64(f.get(n, pd.Timestamp("2099-01-01"))) for n in A["names"]])[None]
    days, I, J, X, K = rows(A, U2, extra=A.get("extra")); S2 = {}
    for s in (20, 40):
        for t in ("rank", "ret"):
            for o in range(0, s, s // 5):
                _, i, j, d, z, _ = scores(A, days, I, J, X, s, t, o, L0); q = np.isfinite(z); o_ = pd.DataFrame(dict(d=d[q], j=j[q], s=z[q])).sort_values(["d", "s"], ascending=[True, False]); S2[s, t, o] = [(k, g.j.to_numpy()) for k, g in o_.groupby("d")]
    W = allv(A, cost, S2, offs=5); C, _ = chain(W, y0, 2026, since=L0); print("floor", fl, stat(C), "mean of eight", stat(W[W.index.year >= y0].mean(axis=1))["cagr"])
