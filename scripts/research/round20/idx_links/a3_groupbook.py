"""Group momentum as an account, against own-stock momentum and shuffled groups. Buy members of the strongest groups, refill weekly."""
from ln import *
z = np.load(D / "gmask.npz", allow_pickle=True); names = list(z["names"]); p = load("2005-01-01"); idx, U = p["idx"], p["U"]; T, N = U.shape; C = p["Cf"]; lg = np.log(C)
M = {k: z[k] for k in names}; mv = lambda n: np.vstack([np.full((n, N), np.nan), lg[n:] - lg[:-n]]); m = {n: mv(n) for n in (20, 60, 120)}; vol = pd.DataFrame(C).pct_change().clip(-.35, .35).rolling(60, min_periods=40).std().to_numpy()
idm = np.full((T, N), -1, "int16")
for k, nm in enumerate(names): idm[M[nm]] = k
def score(idm, w, kind, own=0.):
    g = np.full((T, len(names)), np.nan); x = np.where(U, m[w] / vol / w ** .5, np.nan)
    for k in range(len(names)):
        q = (idm == k) & U; n = q.sum(1); g[:, k] = np.where(n >= 2, np.nanmean(np.where(q, x, np.nan), 1), np.nan)
    G = np.where(idm >= 0, np.take_along_axis(np.hstack([g, np.full((T, 1), np.nan)]), np.where(idm >= 0, idm, len(names)), 1), np.nan)
    if kind == "own": return np.where(np.isfinite(G), x, np.nan)
    return np.where(U, G + own * x, np.nan)
a = int(idx.searchsorted(pd.Timestamp("2006-01-02"))); gate = p["br"] > .4; ex = trails(p, 3.0, 100)
def run(S, **k):
    r = sim(p, S.astype("float32"), a, T - 1, N=10, **k); return r
def line(nm, r): q = met(r); y = years(r); print(f"{nm:<30}", q, " ".join(f"{k}:{v}" for k, v in y.items()), flush=True)
B = {}
for w in (20, 60, 120):
    for own in (0., .3, 1.):
        S = score(idm, w, "g", own); line(f"group w{w} own{own} trail", run(S, exit=ex, gate=gate, minpct=.7)); 
    line(f"own w{w} trail", run(score(idm, w, "own"), exit=ex, gate=gate, minpct=.7))
S = score(idm, 60, "g", .3); line("group w60 own.3 weekly", run(S, gate=gate, keep=2)); line("own w60 weekly", run(score(idm, 60, "own"), gate=gate, keep=2))
rng = np.random.default_rng(1); mem = [j for j in range(N) if (idm[:, j] >= 0).any()]; out = []
for s in range(12):                                             # the same stocks, dealt into random groups of the same sizes
    pm = dict(zip(mem, rng.permutation(mem))); q = np.full_like(idm, -1)
    for j in mem: k = idm[:, pm[j]]; q[:, j] = np.where(idm[:, j] >= 0, np.where(k >= 0, k, np.bincount(k[k >= 0]).argmax() if (k >= 0).any() else -1), -1)
    out.append([met(run(score(q, 60, "g", o), exit=ex, gate=gate, minpct=.7)) for o in (0., .3)])
print("shuffled groups w60 own0 / own.3:"); print(out)
log("a3_groupbook", 14, "named group momentum books and 12 shuffles")
