"""IDX: attention as a filter on breakouts and as an exit from winners. Events: a new 50-day or 250-day high close, a big up day, a 126-day winner; split by how much Wikipedia attention
stands above its own past on that day. Entry at the next open (not when the open is locked at the upper limit), returns against the equal-weight tradable average."""
from idx1 import *
ara = ld("P_ara").astype(bool); xs = np.nan_to_num(r) - np.nan_to_num(np.nanmean(np.where(u.to_numpy(), r, np.nan), 1))[:, None]; cx = np.vstack([np.zeros((1, N)), np.cumsum(xs, 0)]); lrn = lr.to_numpy(); sd = np.sqrt((lr ** 2).rolling(60).mean()).shift(1).to_numpy(); un = u.to_numpy(); rk = r126.where(u).rank(axis=1, pct=True).to_numpy()
EV = {"new250": ld("F_newhi").astype(bool), "new50": ld("F_new50").astype(bool), "bigup": lrn > 2.5 * sd, "bigdn": lrn < -2.5 * sd, "winner": (rk > .8) & (np.arange(T) % 21 == 0)[:, None], "loser": (rk < .2) & (np.arange(T) % 21 == 0)[:, None]}
a0 = idx.searchsorted(pd.Timestamp("2016-07-01")); nxt = np.vstack([ara[1:], np.zeros((1, N), bool)])
for nm, M in EV.items():
    i, k = np.nonzero(M & un & ~nxt); g = (i >= a0) & (i < T - 6); i, k = i[g], k[g]; E = pd.DataFrame(dict(i=i, k=k, yr=idx.year[i]))
    for H in (5, 21, 63): E[f"f{H}"] = cx[np.minimum(i + 1 + H, T), k] - cx[i + 1, k]
    for f in ("a3", "a7", "a28", "yoy28", "lvl"):
        v = F[f].where(live).to_numpy()[pos[i], k]; q = pd.Series(v).groupby(E.yr).rank(pct=True); E["b"] = np.where(np.isnan(v), -1, np.minimum((q * 3).fillna(0).astype(int), 2)); out = []
        for b in (-1, 0, 1, 2):
            z = E[E.b == b]; dd = z.groupby("i")[["f5", "f21", "f63"]].mean(); out.append(f"{'none low  mid  high'.split()[b + 1]} n{len(z):5} " + " ".join(f"{1e2 * dd[c].mean():+5.1f}({dd[c].mean() / dd[c].std() * (len(dd) / h) ** .5:+4.1f})" for c, h in (("f5", 2), ("f21", 10), ("f63", 30))))
        print(f"{nm:6} {f:5} | " + " | ".join(out), flush=True)
