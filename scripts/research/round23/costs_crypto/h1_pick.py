"""Coin Pick Book (16 versions in one account, 2022 to 2025) with the gap. Round 22's one-account code (review_refill/coin_pick.py) makes the trades; only the way the account follows the wanted units is changed. Stops and time exits still trade at once."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
ME = Path(__file__).resolve().parent; sys.path.insert(0, str(ME.parents[1] / "round22/review_refill"))
from coin_pick import *
def acc(T, q=0., cost=1., cap=9., h=7):
    n, SIDE, P, FU = len(T), np.minimum(F.SIDE, cap), F.P4F, F.F4; parts = []
    for v, t in enumerate(T):
        d, i, s = t.d.to_numpy(), t.i.to_numpy(), t.side.to_numpy(); w = 1 / np.clip(F.SG[d, i], .05, None); w = w / pd.Series(w).groupby([d, s]).transform("sum").to_numpy() / 2 / n; hr = t.hours.to_numpy()
        parts.append(pd.DataFrame(dict(d=d, i=i, s=s, w=w, hr=hr, out=np.where(np.isin(t.why, (1, 2)), (hr - 1) // 24, 10 ** 6), ex=t.exit_px.to_numpy(), px0=F.P4[d + 1, i])))
    t = pd.concat(parts, ignore_index=True); by = t.groupby("d").indices; c_ = {k: t[k].to_numpy() for k in t}; E, res, held, C, paid = 1., np.zeros(len(F.days)), {}, len(SIDE), 0.
    sg = pd.DataFrame(P).pct_change(fill_method=None).rolling(30, min_periods=10).std().to_numpy(); U = np.zeros(C); W = np.zeros(C)      # U: held, W: wanted
    for day in range(F.A0 + 1, F.END + 1):
        px, nx = P[day], np.where(np.isfinite(P[day + 1]), P[day + 1], P[day]); E0, new = E, np.zeros(C); held = {a: x for a, x in held.items() if day - a - 1 < h}
        if day - 1 in by: r = by[day - 1]; held[day - 1] = (r, c_["s"][r] * c_["w"][r] * E0 / h / c_["px0"][r])
        for a, (r, u) in held.items(): z = c_["out"][r] >= day - a - 1; np.add.at(new, c_["i"][r[z]], u[z])
        p0 = np.nan_to_num(px); a = np.abs(new) * p0 / E0; m = a[a > 0].mean() if (a > 0).any() else 0; s = np.clip(np.where(np.isfinite(sg[day]), sg[day], .06), .02, .3); g = q * (SIDE * np.maximum(a, m / 2) ** 2 / s ** 2) ** (1 / 3) * E0 / np.where(p0 > 0, p0, 1); e = new - U
        X = np.where(np.abs(e) > g, new - np.sign(e) * g, U) if q else new.copy(); X = np.where((new == 0) | ~np.isfinite(px), 0, X); fee = np.nansum(np.abs(X - U) * p0 * SIDE * cost); pnl = -fee; paid += fee / E0; gap_u = X - new; U = X
        pnl += np.nansum(gap_u * (np.nan_to_num(nx) - p0) - gap_u * p0 * FU[day])
        for a, (r, u) in held.items():
            age = day - a - 1; z = c_["out"][r] >= age; r1, u1 = r[z], u[z]; c, leave = c_["i"][r1], c_["out"][r1] == age; m1 = u1 * (nx[c] - px[c]) - u1 * px[c] * FU[day, c]
            if leave.any(): qq, uq, cq = r1[leave], u1[leave], c[leave]; f = np.abs(uq) * c_["ex"][qq] * SIDE[cq] * cost; m1[leave] = uq * (c_["ex"][qq] - px[cq]) - uq * px[cq] * FU[day, cq] * np.clip((c_["hr"][qq] - 24 * age) / 24, 0, 1) - f; np.add.at(U, c_["i"][qq], -uq); paid += f.sum() / E0
            pnl += np.nansum(m1)
        E += pnl; res[day] = pnl / E0
    return pd.Series(res, F.days).iloc[F.A0 + 1:F.END + 1][CUT], 100 * paid / 4
lab_versions(); print("versions", len(GOT)); chk = account(GOT)[CUT]; f = lambda x: f"{100 * ((1 + x).prod() ** (365 / len(x)) - 1):.1f}/{x.mean() / x.std() * 365 ** .5:.2f}"
for cap in (9., .0015):
    for k in (1., 2.):
        b, pb = acc(GOT, 0., k, cap)
        if k == 1 and cap == 9.: print("check: my copy without a gap against round 22's account, largest daily difference", float((b - chk).abs().max()))
        for q in (.03, .05, .075, .1): x, pq = acc(GOT, q, k, cap); z = x * b.std() / x.std() - b; print(f"memes {'1%' if cap > 1 else '.15%'} {k:.0f}x: {f(b)} to {f(x)} at {q}, cost {pb:.1f} to {pq:.1f}, gain {36500 * z.mean():+.1f} t {z.mean() / z.std() * len(z) ** .5:.1f} |", " ".join(f"{100 * v.sum():+.1f}" for _, v in z.groupby(z.index.year)), flush=True)
