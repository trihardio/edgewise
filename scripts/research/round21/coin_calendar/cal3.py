"""Busy calendars as a ranking: coins with many (or unusually many) dated events posted lately against coins with few. Long the top fifth, short the bottom fifth, weekly, costs on turnover, funding on both sides."""
import itertools; from cc import *; from cats import cats
z = pd.read_parquet(D / "cal.parquet"); z["d"] = ((z.ts - T0).dt.total_seconds() // 86400).astype(int); z = z[(z.d >= 0) & (z.d < ND)]; z["c"] = z.title.map(cats); n0 = max(int(z.d.min()), 400)
c = np.asarray(np.load(S / "dopen.npy", mmap_mode="r"), np.float64); v = np.asarray(np.load(S / "dqv.npy", mmap_mode="r"), np.float64); nd = min(c.shape[1], ND); f = np.nan_to_num(np.asarray(fu[:, :nd * 24], np.float32)).reshape(NC, nd, 24).sum(2)
R = np.full((NC, nd), np.nan); R[:, :-1] = c[:, 1:nd] / c[:, :nd - 1] - 1; R = np.clip(R, -.9, 3)
vol = pd.DataFrame(np.nan_to_num(v[:, :nd]).T).rolling(14).median().shift(1).values.T
K = dict(all=None, ama={"ama"}, listing={"listing"}, conf={"conf", "meet"}, build={"release", "mainnet", "upgrade", "update", "testnet"}, contest={"contest", "airdrop"}, partner={"partner"})
cum = {}
for k, s in K.items(): q = z if s is None else z[z.c.map(lambda a: bool(s & set(a)))]; X = np.zeros((NC, nd)); np.add.at(X, (q.i.values, q.d.values), 1); cum[k] = np.cumsum(X, 1)
def sig(k, L, rel):
    """events posted in the L days that ended yesterday, less the coin's own usual pace over 180 days when rel"""
    a = cum[k]; s = np.zeros_like(a); s[:, L + 1:] = a[:, L:-1] - a[:, :-L - 1]
    if rel: b = np.zeros_like(a); b[:, 181:] = a[:, 180:-1] - a[:, :-181]; s = s - b * L / 180
    return s
def run(s, hold=7, side=1, mult=1.):
    w = np.zeros((NC, nd))
    for d in range(n0, nd):
        if (d - n0) % hold: w[:, d] = w[:, d - 1]; continue
        g = np.flatnonzero((vol[:, d] > 3e6) & np.isfinite(R[:, d - 1]) & (cum["all"][:, d - 1] > 0));
        if len(g) < 30: continue
        x = s[g, d] + 1e-6 * np.log(vol[g, d]) * 0; o = np.argsort(x + 1e-9 * np.random.default_rng(d).random(len(g))); n = len(g) // 5; w[g[o[-n:]], d] = .5 / n * side; w[g[o[:n]], d] = -.5 / n * side
    t = np.abs(np.diff(w, axis=1, prepend=0)); r = np.nansum(w * (np.nan_to_num(R) - f), 0) - (t * COST[:, None]).sum(0) * mult; return r
A, N = [], []
for k, L, rel, sd in itertools.product(K, (7, 14, 30, 90), (0, 1), (1, -1)): A.append(run(sig(k, L, rel), side=sd)); N.append((k, L, rel, sd))
A = np.array(A)[:, :nd]; A = np.pad(A, ((0, 0), (0, ND - nd))); a0 = n0; sh = A[:, a0:].mean(1) / A[:, a0:].std(1) * 365 ** .5; print("versions", len(N), "median Sharpe", np.median(sh).round(2), "best", [(N[k], round(sh[k], 2)) for k in np.argsort(-sh)[:5]])
y0 = YR[n0] + 1 if YR[n0] + 1 >= 2022 else 2022
for q in (1, 5): r, pk = roll(A, y0, q, a0); print("ROLL", q, st(r), {k: float(v) for k, v in yrs(r, YR[YR >= y0]).items()})
