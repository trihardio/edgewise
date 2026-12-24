"""Reviewer's own search, yearly picking and account with a grammar of his own (not the lab's). usage: my_run.py search kind seed | acct"""
import sys, ctypes, subprocess, json, itertools
import numpy as np, pandas as pd
from pathlib import Path
ME = Path(__file__).resolve().parent; D = ME / "data"; so = D / "my.so"
if not so.exists() or so.stat().st_mtime < (ME / "my.c").stat().st_mtime: subprocess.run(["clang", "-O3", "-ffast-math", "-fno-finite-math-only", "-shared", "-o", so, ME / "my.c"], check=True)
L = ctypes.CDLL(str(so)); P = lambda a: a.ctypes.data_as(ctypes.c_void_p) if a is not None else None
S = np.load(D / "S.npy"); VOL = np.load(D / "VOL.npy"); M = np.ascontiguousarray(np.load(D / "M.npy")); names = np.load(D / "names.npy"); syms = np.load(D / "syms.npy"); G = len(S); N = len(syms); T = G * 4; NS = M.shape[1]
ix = pd.date_range("2020-01-01", periods=T, freq="h", tz="UTC"); g4 = ix[::4]; week = np.arange(G) // 42; W = week[-1] + 1
cst = np.where(np.isin(syms, ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"]), .0007, .0015).astype(np.float32)
def grammar(kind, seed, n=2000):
    r = np.random.default_rng(10_000 + seed); F = np.full((n, 8), -1, np.int32); s = np.zeros((n, 3), np.float32); hold = [2, 3, 6, 12, 18] if kind == "all" else [12, 18, 30, 42, 60]
    for i in range(n):
        m = r.choice([1, 2, 3], p=[.25, .45, .3]); F[i, :m] = r.choice(len(names), m, replace=False); s[i, :m] = r.choice([-1, 1], m) * r.choice([.5, 1], m)
        if r.random() < .2: F[i, 3] = r.integers(len(names))
        if r.random() < .4: F[i, 4] = r.integers(NS); F[i, 5] = r.integers(3)
        F[i, 6] = r.choice(hold); F[i, 7] = r.random() < .6
    return F, s
def r4():
    f = D / "R4.npy"
    if not f.exists():
        R, Fh = np.load(D / "Rh.npy", mmap_mode="r"), np.load(D / "Fh.npy", mmap_mode="r"); x = np.zeros((G, N), np.float32)
        for i in range(N): a = (1 + R[i].astype(float)).reshape(-1, 4).prod(1) - 1; fu = np.r_[Fh[i][1:], 0].reshape(-1, 4).sum(1); x[:, i] = a - fu
        np.save(f, x)
    return np.load(f)
def search(kind, seed):
    Z = np.load(D / "Z.npy"); R4 = r4(); F, s = grammar(kind, seed); wg, wc = np.zeros((len(F), W), np.float32), np.zeros((len(F), W), np.float32)
    for i in range(len(F)): one(Z, R4, F[i].copy(), s[i].copy(), wg, wc, i)
    np.savez(D / f"w_{kind}{seed}.npz", wg=wg, wc=wc); a = wg.mean(1) / wg.std(1) * 52 ** .5; print(kind, seed, "gross Sharpe of the 2,000: 5/50/95%", np.percentile(a, [5, 50, 95]).round(2), "best net", np.max((np.abs(wg.mean(1)) - wc.mean(1)) / wg.std(1) * 52 ** .5).round(2))
def one(Z, R4, F, s, wg, wc, i):
    a, b = np.zeros(W, np.float32), np.zeros(W, np.float32); L.run(P(Z), P(M), G, NS, N, P(S), P(VOL), P(R4), P(cst), P(F), P(s), None, None, P(a), P(b), 0, G); wg[i], wc[i] = a, b
def picks(wg, wc, y, lam):
    n = int((g4 < pd.Timestamp(f"{y}-01-01", tz="UTC")).sum()) // 42; g, c = wg[:, 8:n], wc[:, 8:n]; sd = g.std(1) + 1e-9; m = g.mean(1); sc = (np.abs(m) - lam * c.mean(1)) / sd; C = (g - m[:, None]) / sd[:, None] / np.sqrt(g.shape[1]); C *= np.sign(m)[:, None]; sel = []
    for i in np.argsort(-sc)[:1200]:
        if sc[i] <= 0: break
        if not sel or (C[sel] @ C[i]).max() < .6: sel.append(i)
        if len(sel) == 300: break
    w = np.zeros(len(g))
    for k in (40, 100, 300): q = sel[:k]; w[q] += np.sign(m[q]) / sd[q] / len(q)
    return w
def target(kind, seed, lam, years=range(2021, 2027), wfile=None):
    f = D / f"tg_{kind}{seed}_{lam}.npy"
    if f.exists(): return np.load(f)
    Z = np.load(D / "Z.npy"); q = np.load(D / f"w_{kind}{seed}.npz"); F, s = grammar(kind, seed); out = np.zeros((G, N), np.float32); R4 = r4(); yy = g4.year.to_numpy(); A = np.zeros((len(F), G), np.float32)
    for y in years: A[:, yy == y] = picks(q["wg"], q["wc"], y, lam)[:, None]
    for i in np.nonzero((A != 0).any(1))[0]: L.run(P(Z), P(M), G, NS, N, P(S), P(VOL), P(R4), P(cst), P(F[i].copy()), P(s[i].copy()), P(A[i].copy()), P(out), None, None, 0, G)
    np.save(f, out); return out
def norm(x):  # gross 1.0 on the average of the past 30 days, today's bar included (known)
    a = pd.Series(np.abs(x).sum(1)); a = a.where(a > 0).rolling(180, min_periods=1).mean().to_numpy(); return (x / np.where(a > 0, a, np.inf)[:, None]).astype(np.float32)
_mm = {}
def account(tg, band, edge, lag=0, mult=1., cost=None, h0=None, pnl=False):
    if not _mm: _mm.update(R=np.load(D / "Rh.npy"), F=np.load(D / "Fh.npy"), O=np.load(D / "O.npy"))
    h0 = h0 if h0 is not None else int(np.searchsorted(ix, pd.Timestamp("2021-01-01", tz="UTC"))); ret, tu, gr = np.zeros(T), np.zeros(T), np.zeros(T); pc = np.zeros((T // 24, N), np.float32) if pnl else None
    L.acct(P(tg), G, N, T, P(_mm["R"]), P(_mm["F"]), P(_mm["O"]), P(cst if cost is None else cost), ctypes.c_float(band), int(edge), lag, h0, ctypes.c_float(mult), P(ret), P(tu), P(gr), P(pc))
    d = pd.Series((1 + ret).reshape(-1, 24).prod(1) - 1, ix[::24]); return (d, tu.reshape(-1, 24).sum(1), gr.reshape(-1, 24).mean(1), pc) if pnl else d
def stats(d, a="2022-01-01", b="2026-11-30"):
    d = d[a:b]; e = (1 + d).cumprod(); return dict(cagr=round(100 * (e.iloc[-1] ** (365 / len(d)) - 1), 1), sh=round(d.mean() / d.std() * 365 ** .5, 2), dd=round(100 * (1 - e / e.cummax().clip(lower=1)).max(), 1), yrs={y: round(100 * ((1 + x).prod() - 1), 1) for y, x in d.groupby(d.index.year)})
BANDS = [.001, .002, .003, .006, .01, .015]
def chain(res):  # res: config -> daily; each January take the best Sharpe since 2021
    out = []; ch = {}
    for y in range(2022, 2027): k = max(res, key=lambda k: (lambda d: d.mean() / d.std())(res[k]["2021-01-01":f"{y-1}-12-31"])); ch[y] = k; out.append(res[k][str(y)])
    return pd.concat(out), ch
if __name__ == "__main__":
    if sys.argv[1] == "search": search(sys.argv[2], int(sys.argv[3]))
    if sys.argv[1] == "acct":
        bags = [("all", 1), ("all", 2), ("all", 5), ("all", 6), ("wk", 8), ("wk", 9)]; res = {}; r2 = {}; TG = {}
        for lam in (.2, .5, 1.):
            x = sum(norm(target(k, s, lam)) for k, s in bags) / 6; np.save(D / f"six_{lam}.npy", x)
            for sm in (0, 24, 72):
                z = norm(pd.DataFrame(x).ewm(halflife=sm / 4).mean().to_numpy(np.float32) * (x != 0) if sm else x)
                for b, e in itertools.product(BANDS, (0, 1)): res[(lam, sm, b, e)] = account(z, b, e); r2[(lam, sm, b, e)] = account(z, b, e, mult=2.)
        import pickle; pickle.dump((res, r2), open(D / "res.pkl", "wb")); d, ch = chain(res); print(ch); print("own rebuild 1x", stats(d)); print("2x cost", stats(pd.concat([r2[ch[y]][str(y)] for y in ch])))
        a = [stats(v)["sh"] for v in res.values()]; print("all settings, Sharpe 2022-26 min/median/max", min(a), np.median(a), max(a)); d.rename("ret").rename_axis("date").to_csv(D / "own.csv")
        l = pd.read_csv(ME.parent / "hourly_miner/returns_six.csv", index_col=0, parse_dates=True).ret; l.index = l.index.tz_localize("UTC") if l.index.tz is None else l.index; j = pd.concat([d, l], axis=1).dropna(); print("correlation with lab", round(j.corr().iloc[0, 1], 2), "lab file", stats(l))
