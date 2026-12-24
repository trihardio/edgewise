"""Final proof: every version is the average of ten start days (20- and 40-day steps alike), zero prices removed, gate repaired; then the yearly choice from earlier years. chain_days.py sg|hk|my <min value a day>"""
import sys, numpy as np, pandas as pd, warnings
from feat import *; from learn import scores, picks, ybyy
from book import book, stats
warnings.filterwarnings("ignore"); m, mn = sys.argv[1], float(sys.argv[2]); px, Y0, a0 = {"sg": (.05, 2001, 2003), "hk": (0, 2010, 2012), "my": (.1, 2005, 2007)}[m]
A = load(m)
for k in "ohlc": A[k] = np.where(A["c"] > 1e-6, A[k], np.nan).astype("float32")
A["can"] &= np.isfinite(A["c"]); dt = pd.DatetimeIndex(A["dates"]); T = len(dt); dd, L = dead(A["c"]); C = ff(A["c"]); can = A["can"]; yr = np.asarray(dt.year); s0 = np.searchsorted(dt, pd.Timestamp(f"{Y0}-01-01")); G = {}; TOP = []
r1 = np.ones_like(C); x = C[1:] / C[:-1]; r1[1:] = np.where(np.isfinite(x), np.minimum(x, 1.5), 1); CAP = np.cumprod(r1, 0, dtype="float64"); del r1, x
for step, jump in ((20, 2), (40, 4)):
    for off in range(0, step, jump):
        days = np.arange(260 + off, T - 2, step); F = facts(A, days, m); R = forward(A, days, dd, L); y = yr[days]; ok = (F["traded60"] > .85) & (F["value"] > mn) & can[days] & (A["raw"][days] >= px); ok &= A["known"][days] if "known" in A else True; lr = np.zeros(T)
        for i in range(len(days)): u = ok[i]; a = days[i] + 1; b = days[i + 1] + 1 if i + 1 < len(days) else T - 1; p = C[a:b + 1, u] / C[a, u]; e = np.nanmean(p, 1); lr[a + 1:b + 1] = np.nan_to_num(e[1:] / e[:-1] - 1)
        ix = np.cumprod(1 + lr); g = ix > pd.Series(ix).rolling(200, 1).mean().to_numpy(); G.setdefault(f"list {step}", []).append(lr)
        for kind in ("rank", "ret"):
            S, _ = scores(F, np.where(ok, R, np.nan), ok & np.isfinite(R), y, Y0, kind); S = np.where(ok, S, np.nan)
            for gg in (g, None):
                P = picks(S, days, 20, 2.5, gg); v = f"{step} {kind} {'gate' if gg is not None else 'always'}"
                for tag, x, CC in (("", 1, C), (" 2x", 2, C), (" cap", 1, CAP)):
                    r, tn, tr = book(CC, can, x * A["buy"], x * A["sell"], P, dd, L, s0); G.setdefault(v + tag, []).append(r)
                    if not tag: TOP.append((v, tn[s0:].mean() * 250, *(lambda z: (len(z), np.mean(z > 0) * 100, z.mean() * 100))(np.array([q[3] for q in tr]))))
G = pd.DataFrame({k: np.mean(v, 0) for k, v in G.items()}, index=dt); G.to_parquet(D / f"{m}_days.parquet"); f = lambda r: {k: round(float(v), 2) for k, v in stats(np.asarray(r)).items()}
Q = pd.DataFrame(TOP, columns=["v", "turnover a year", "trades", "win %", "avg trade %"]).groupby("v").mean().round(1); print(Q.to_string())
V = [c for c in G if c.split()[-1] in ("gate", "always")]; K = yr >= a0
for c in [*V, "list 20"]: print(m, c, f(G[c][K]))
ch = {t: pd.Series(0.0, index=dt) for t in ("", " 2x", " cap")}; why = {}
for Y in range(a0, yr.max() + 1):
    p = G[V][(yr >= Y0) & (yr < Y)]; b = (p.mean() / p.std()).idxmax(); why[Y] = b
    for t in ch: ch[t][yr == Y] = G[b + t][yr == Y]
z = ch[""][K]; w = z.resample("ME").apply(lambda q: np.prod(1 + q) - 1); Yb = ybyy(z.to_numpy(), z.index); n = len(z)
print(m, "CHAIN", f(z), "monthly sharpe", round(float(w.mean() / w.std() * 12**.5), 2), "| double cost", f(ch[" 2x"][K]), "| gains capped at 50% a day", f(ch[" cap"][K]), "| without", Yb.idxmax(), f(z[z.index.year != Yb.idxmax()])); print("years", Yb.round(0).astype(int).to_dict()); print("choices", why)
z.rename("ret").rename_axis("date").to_csv(H / f"returns_{m}_quality.csv"); open(D / "trials_count.txt", "a").write(f"chain_days {m} 8\n")
