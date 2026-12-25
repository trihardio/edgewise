"""Cheaper hedge for Filing Drift: the same share of the small-company index held through an IWM short, futures, or a short fund bought with the idle money (real daily NAVs of RWM -1x, TWM -2x, SRTY -3x)."""
from usfd import *
z = np.load(MY / "data/fd.npz"); m = yr >= 2016; n = pd.read_parquet(RS / "round21/etf_flows/data/nav.parquet"); n["d"] = n.d.values.astype("datetime64[D]"); NAV = {}
bo = pd.read_csv(RS / "round22/us_books_2/data/borrow.csv", index_col=0); G = (bo[["RWM", "TWM", "SRTY"]].mean(1) - bo[["SH", "SDS", "SPXU"]].mean(1)) / 100; SW = np.array([G.get(y, G.mean()) for y in yr])
for s, L in (("RWM", 1), ("TWM", 2), ("SRTY", 3)):
    x = n[n.s == s].drop_duplicates("d").set_index("d").nav.reindex(days).ffill().values; f = np.nan_to_num(np.r_[0, x[1:] / x[:-1] - 1]); r_ = f + L * iwm - (1 + L) * TB; bad = np.abs(r_) > .02 * L; mo = days.astype("datetime64[M]").astype(int) % 12 + 1; dm = (days - days.astype("datetime64[M]")).astype(int) + 1; dist = (r_ < -.0015 * L) & ~bad & np.isin(mo, (3, 6, 9, 12)) & (dm >= 14) & ((yr >= 2017) | (mo == 12)); ex = np.where(dist, -r_, 0.); print(s, "days", days[np.isfinite(x)][[0, -1]], "gaps over 2%:", {str(days[i]): round(float(r_[i]), 3) for i in np.flatnonzero(bad & m)[:6]}, "days with a payout-sized drop", int((dist & m).sum()), "points a year", round(100 * r_[dist & m].sum() * 252 / m.sum(), 2)); NAV[L] = (np.where(bad, -L * iwm + (1 + L) * TB, f + ex), dist)
cs = lambda x: np.cumsum(np.log1p(x)); g_ = cs(iwm) - cs(spy); lv = np.exp(cs(iwm)); ma = pd.Series(lv).rolling(200).mean().values; SIG = [np.ones(T)] + [np.r_[np.zeros(w), (g_[w:] < g_[:-w]) * 1.] for w in (21, 63, 126)] + [(lv < ma) * 1.]
def hedge(r, inv, kind="short", cost=1., band=0., fixed=None, borrow=.015, like=None):
    """same 11 forms and January choice as base.hedged; kind short | future | 1 2 3 (fund of that leverage); band: change the hedge only when it is off by this share of the account"""
    B, X = [r], [np.zeros((3, T))]
    for h in (.5, 1.):
        for s in SIG:
            tgt = np.r_[0, (h * s * inv)[:-1]]; w = tgt.copy(); ch = np.zeros(T); L = kind if isinstance(kind, int) else 1
            if isinstance(kind, int): full = tgt; tgt = np.minimum(tgt, L * np.r_[0, np.maximum(1 - inv[:-1], 0)]); rest = full - tgt
            a = 0.
            for t in range(1, T):
                a *= (1 + (NAV[L][0][t - 1] if isinstance(kind, int) else iwm[t - 1])) / (1 + r[t - 1]) if band else (1 + (NAV[L][0][t - 1] if isinstance(kind, int) else iwm[t - 1]))
                if abs(tgt[t] - a) > band or tgt[t] == 0: ch[t] = abs(tgt[t] - a); a = tgt[t]
                w[t] = a
            if kind == "short": p, c, f_ = -w * iwm, ch * .0005 * cost, w * borrow * cost / 252
            elif kind == "future": p, c, f_ = -w * iwm + w * TB, ch * .0002 * cost, w * SW / 252
            else: p, c, f_ = w / L * (NAV[L][0] - TB), ch / L * .0005 * cost, np.zeros(T)
            if isinstance(kind, int): dr = np.r_[0, rest[:-1] * (1 + iwm[:-1])]; p = p - rest * iwm; c = c + abs(rest - dr) * .0005 * cost; f_ = rest * borrow * cost / 252; w = w + rest      # what the idle money cannot cover stays an IWM short
            B.append(r + p - c - f_); X.append(np.array([c, f_, w]))
    B = np.array(B); o = r.copy(); C = {}; x = np.zeros((3, T))
    for Y in range(2016, 2027): q = (yr >= 2015) & (yr < Y); C[Y] = like[Y] if like else int(np.argmax([sh(b_[q]) for b_ in B])) if fixed is None else fixed; o[yr == Y] = B[C[Y], yr == Y]; x[:, yr == Y] = X[C[Y]][:, yr == Y]
    return o, x, C
if __name__ == "__main__":
    n_ = 0; keep = {}
    for cost in (1., 2.):
        r, v = z[f"plain{cost:.0f}"], z[f"inv{cost:.0f}"]; base_, x0, C0 = hedge(r, v, cost=cost); assert cost > 1 or np.abs(base_ - z["one1"])[m].max() < 1e-9
        for nm, kw in (("IWM short (live)", {}), ("IWM short, band 2%", dict(band=.02)), ("IWM short, band 4%", dict(band=.04)), ("futures", dict(kind="future")), ("futures, band 2%", dict(kind="future", band=.02)), ("RWM bought", dict(kind=1)), ("RWM, band 2%", dict(kind=1, band=.02)), ("RWM, band 4%", dict(kind=1, band=.04)), ("TWM", dict(kind=2)), ("TWM, band 2%", dict(kind=2, band=.02)), ("TWM, band 4%", dict(kind=2, band=.04)), ("SRTY, band 2%", dict(kind=3, band=.02))):
            o, x, C = hedge(r, v, cost=cost, like=C0, **kw); show(f"{cost:.0f}x {nm}", o); q = 100 * 252 * x[:, m].mean(1); print(f"      trading {q[0]:.2f} borrow {q[1]:.2f} points a year, hedge {q[2] / 25200:.2f} of the account;"); diff("less live form", o, base_); keep[f"{nm}|{cost:.0f}"] = o; n_ += 1
    np.savez(MY / "data/us2.npz", **keep)
    with open(MY / "trials.csv", "a") as f_: f_.write(f"us2,{n_},\"Filing Drift hedge: short, futures, short funds, bands\"\n")
    for L in (1, 2, 3): f, d = NAV[L]; print(L, "x fund: NAV with payouts back, less -L x index + (1+L) x bills, points a year:", {int(Y): round(100 * (f + L * iwm - (1 + L) * TB)[yr == Y].sum(), 2) for Y in range(2016, 2027)}, "payout days", int((d & m).sum()))
