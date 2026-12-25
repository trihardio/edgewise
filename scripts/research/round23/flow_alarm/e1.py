"""The Flow Book with a live and with a dead signal, day by day, 2021 to 21 December 2026.
Dead = the book's risk positions handed to other coins of its own universe; a coin keeps its partner for as long as both are in the universe, so turnover stays like the real one's.
Half dead = half real, half shuffled positions. Same swings target, band, costs, funding. Beside the money: how well yesterday's positions ranked today's coin returns."""
from c import *
sys.path.insert(0, str(RS / "round19/flowbook")); import december as DEC, core, v2
K = 24; P = DEC.PX(); m = lambda x, n: x.rolling(n, min_periods=max(1, int(n * .7))).mean(); s_ = lambda x, n: x.rolling(n, min_periods=int(n * .8)).sum(); sf = (2 * P.taker - 1) * P.qv; oi, oiv, ls, ta = (P.fact(k) for k in ("oi_last", "oiv_last", "ls_mean", "tta_mean"))
F = {f"tk{n}": m(P.taker, n) for n in (1, 3, 7, 14, 28)} | {f"fu{n}": m(P.fund, n) for n in (1, 3, 7, 14)} | {"flow_oi7": s_(sf, 7) / m(oiv, 7), "flow_oi28": s_(sf, 28) / m(oiv, 28), "ls7": m(ls, 7), "ls_chg": ls / m(ls, 30), "oi7": oi / oi.shift(7), "oi30": oi / oi.shift(30), "tta7": m(ta, 7)}
G = core.Sig.__new__(core.Sig); G.P, G.R, G.c = P, {k: v.to_numpy(np.float32) for k, v in F.items()}, {}; del F, oi, oiv, ls, ta, sf
T = v2.book_v2(P, G); TR = v2.trend(P); X = (T + TR).to_numpy(); di = P.idx.tz_localize(None); vol = P.vol.clip(lower=.01).to_numpy(); U = P.uni(150).to_numpy(); held = (np.abs(X) > 1e-9) | U; Z = np.where(held, np.nan_to_num(X * vol), 0.)
net = P.net.to_numpy(); fp = P.fp.to_numpy(); ok = P.o.notna().to_numpy(); rng = np.random.default_rng(23)
same = []
def partner(rng):
    n = X.shape[1]; mp = np.full(n, -1); out = np.zeros(X.shape, np.int32)
    for t in range(len(X)):
        u = held[t]; good = u & (mp >= 0); good[good] = u[mp[good]]; mp[~good] = -1; free = np.flatnonzero(u & (mp < 0)); src = np.setdiff1d(np.flatnonzero(u), mp[mp >= 0], assume_unique=True); mp[free] = rng.permutation(src); on = np.flatnonzero(u)
        for f in free: j = rng.choice(on); mp[f], mp[j] = mp[j], mp[f]          # a coin that enters alone would get itself
        same.append(float((mp[on] == on).mean())) if len(on) else None; out[t] = np.where(mp >= 0, mp, 0)
    return out
def ranks(A, M):
    return pd.DataFrame(np.where(M, A, np.nan)).rank(axis=1).to_numpy()
def ic(z, r, M):
    """rank correlation of yesterday's positions with today's returns, over the coins of yesterday's universe that traded"""
    z, M = np.vstack([np.zeros(z.shape[1]), z[:-1]]), np.vstack([np.zeros(M.shape[1], bool), M[:-1]]) & ok & np.isfinite(r); a, b = ranks(z, M), ranks(r, M); a = np.nan_to_num(a - np.nanmean(a, 1, keepdims=True)); b = np.nan_to_num(b - np.nanmean(b, 1, keepdims=True)); return (a * b).sum(1) / np.sqrt((a * a).sum(1) * (b * b).sum(1))
def money(z):
    Y = pd.DataFrame(np.where(held, z / vol, 0.), P.idx, P.cols).fillna(0.); A = core.band(P, core.vol_target(P, Y), .002); x = core.pnl(P, A); x2 = core.pnl(P, A, 2); W = A.shift(1).fillna(0).to_numpy(); f = -(W * fp).sum(1); gross = np.abs(W).sum(1)
    pr = (W * P.ret.fillna(0).to_numpy()).sum(1); return np.column_stack([x, x - x2, f, pr, gross])          # after costs, cost, funding, price, gross
zr = np.nan_to_num(net / np.vstack([np.full(vol.shape[1], np.nan), vol[:-1]]), posinf=0, neginf=0); zr = np.where(ok, np.clip(zr, -4, 4), np.nan); U100 = P.uni(100).to_numpy()
def zic(z, M):
    """the same with clipped returns in units of each coin's swing"""
    z, M = np.vstack([np.zeros(z.shape[1]), z[:-1]]), np.vstack([np.zeros(M.shape[1], bool), M[:-1]]) & np.isfinite(zr); a = ranks(z, M); a = np.nan_to_num(a - np.nanmean(a, 1, keepdims=True)); b = np.where(M, zr, np.nan); b = np.nan_to_num(b - np.nanmean(b, 1, keepdims=True)); return (a * b).sum(1) / np.sqrt((a * a).sum(1) * (b * b).sum(1))
def ev(z): return np.column_stack([money(z), ic(z, net, U), ic(z, net, U100), zic(z, U)])
COL = ["ret", "cost", "fund", "price", "gross", "ic150", "ic100", "zic"]; O = {}; O["real"] = ev(Z)
print("real 2022-", {c: round(sh(O["real"][di >= "2022", j]), 2) for j, c in enumerate(COL)}, flush=True)
for g in ("flowM", "carryM", "crowd", "flowOI"): O["s_" + g] = np.nan_to_num(np.column_stack([ic(np.nan_to_num(G((g,), 150).to_numpy()), net, U), zic(np.nan_to_num(G((g,), 150).to_numpy()), U)]))
for k in range(K):
    mp = partner(rng); q = np.take_along_axis(Z, mp, 1) * held; O[f"dead{k}"] = ev(q); O[f"half{k}"] = ev(.5 * Z + .5 * q); print(k, {c: round(sh(O[f'dead{k}'][di >= '2022', j]), 2) for j, c in enumerate(COL) if j not in (1, 4)}, round(sh(O[f'half{k}'][di >= '2022', 0]), 2), flush=True)
print('coins that kept their own position', round(np.mean(same), 4)); np.savez_compressed(D / "e1.npz", days=di.to_numpy(), cols=COL, **O)
