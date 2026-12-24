"""Ranking for a purchase in the closing auction of the reaction day: only facts known at 15:50. Reports that became public on the day itself are replaced by the one before; filings counted by day (h_) are left out. -> jr.npz: lag (price, accounts, 8-K items, insiders), lag_ph (with phrase flags of releases that were public before the open)"""
import sys; sys.argv = ["jr4", "x", "k8_x.npz"]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import jr; from jr import *
from ph import hits
i = np.flatnonzero(J); key = e.j.values[i].astype("i8") * 10000 + e.k.values[i]; z = np.load(UF / "evt2.npz"); nz = z["names"]; use = [q for q, n in enumerate(nz) if n[:2] in ("f_", "v_")]; fj, fa = z["j"].astype("i8"), z["a"].astype("i8"); o = np.argsort(fj * 10000 + fa, kind="stable"); ky = (fj * 10000 + fa)[o]; p = np.searchsorted(ky, key - 1, side="right") - 1; ok = (p >= 0) & (fj[o][np.maximum(p, 0)] == e.j.values[i]) & (key - ky[np.maximum(p, 0)] < 200); FX = z["X"][:, use][o[np.maximum(p, 0)]]; FX[~ok] = np.nan
c = np.array([ix[n] for n in nz[use]]); X2 = np.array(X); same_day = np.nanmean(np.nan_to_num(X2[i, ix["rep_age"]], nan=9) == 0); X2[np.ix_(i, c)] = FX; X2[i, ix["rep_age"]] = np.where(ok, key - ky[np.maximum(p, 0)], np.nan); print("jumps", len(i), "report public the same day %.2f" % same_day, "accounts known %.2f" % ok.mean())
kall = e.j.values.astype("i8") * 10000 + e.k.values; F = np.stack([np.isin(kall, q.j.values.astype("i8") * 10000 + q.k.values).astype("f4") for q in (hits(n) for n in ("guideup+guideup2+gup3+gup4", "prelimup", "beatexp", "backlog", "buyback", "initguide", "reaffirm", "fakecut", "debtfree", "contract", "raisediv", "firstprofit", "regained", "regdirect"))], 1)
base = [q for q, n in enumerate(nm) if not n.startswith("h_")]; jr.X = np.c_[X2, F]; P0 = X.shape[1]; z_ = dict(np.load(W / "jr.npz"))
for n, cs in (("lag", base), ("lag_ph", base + list(range(P0, P0 + F.shape[1])))): z_[n] = rel(np.mean([jr.ridge(J, H, 1.01, cols=np.array(cs)) for H in (21, 42)], 0), J)
np.savez(W / "jr.tmp.npz", **z_); (W / "jr.tmp.npz").rename(W / "jr.npz"); hs = spread(e.j.values, np.minimum(ENT, T - 1), e.mc.values)
for n in ("price", "jr1.0", "lag", "lag_ph"):
    r = z_[n]
    for a, b in ((.8, 1.1), (.5, .8), (0, .5)): u = (r >= a) & (r < b) & (hs < .015) & (e.day0.values > .05) & (e.y.values >= 2016); f = [cm(e[f"x{h}"].values[u], e.k.values[u]) for h in (21, 42)]; print(f"{n:10s} {a}-{b} n{u.sum():5d}", " ".join("%.1f(%.1f)" % (100 * q[0], q[1]) for q in f))
