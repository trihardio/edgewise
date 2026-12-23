"""Development look: spread of quintiles against the universe mean, month by month, up to DEV_END only."""
from lib import *
b = np.load(D / "base.npz"); B = {k: b[k] for k in b.files if k != "t"}; t = b["t"]; Y = yr[t]
def uni(lo=1e8, hi=1e10, pmin=3): return (B["p"] >= pmin) & (B["mc"] >= lo) & (B["mc"] < hi) & (B["stale"] <= 3) & (B["n60"] > 30) & np.isfinite(B["fwd"])
def qt(F, U, y0=2012, y1=2019, q=5, fwd=None):
    """mean forward return minus universe mean, by quantile of F (low to high); t-stat of the ends; monthly series of top minus bottom"""
    fw = np.clip(B["fwd"] if fwd is None else fwd, -1, 3); out = []
    for m in np.flatnonzero((Y >= y0) & (Y <= y1) & (np.arange(len(t)) < len(t) - 2)):
        k = np.flatnonzero(U[m] & np.isfinite(F[m]))
        if len(k) < 100: continue
        r = np.argsort(np.argsort(F[m, k], kind="stable"), kind="stable") * q // len(k); x = fw[m, k]; mu = fw[m, U[m]].mean(); out.append([x[r == i].mean() - mu for i in range(q)])
    o = np.array(out); s = o.mean(0) * 1200; ts = o.mean(0) / o.std(0) * np.sqrt(len(o)); ls = o[:, -1] - o[:, 0]; return s, ts, ls.mean() * 1200, ls.mean() / ls.std() * np.sqrt(len(ls)), len(o)
def show(nm, F, U, **k): s, ts, l, lt, n = qt(F, U, **k); print(f"{nm:14s}", " ".join(f"{a:6.1f}({b:4.1f})" for a, b in zip(s, ts)), f"| hi-lo {l:6.1f} t {lt:5.1f} n {n}", flush=True)
if __name__ == "__main__":
    U = uni()
    for nm, u in (("all", U), ("100-500m", uni(1e8, 5e8)), ("0.5-2b", uni(5e8, 2e9)), ("2-10b", uni(2e9, 1e10))):
        print(nm, "a year in % over the universe mean, quintiles low to high (t)")
        for f in ("iss3", "iss12", "iss24", "iss36", "iss60"): show(f, B[f], u)
    print("price facts")
    for f in ("r1", "r6", "r12_1", "r36", "hi52", "sd60", "sd250", "mc", "age"): show(f, B[f], U)
