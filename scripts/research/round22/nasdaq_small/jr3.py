"""Does the wording of the release help the jump ranking? 16 phrase flags of the same session added to the ridge -> jr.npz: price_ph, all_ph"""
import sys; sys.argv = ["jr3", "x", "k8_x.npz"]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import jr; from jr import *
from ph import hits
NMS = ["guideup+guideup2+gup3+gup4", "prelimup", "beatexp", "backlog", "buyback", "initguide", "reaffirm", "fakecut", "debtfree", "contract", "bigorder", "raisediv", "firstprofit", "regained", "bidlow", "regdirect"]
key = e.j.values.astype("i8") * 10000 + e.k.values; F = []
for n in NMS:
    try: q = hits(n)
    except ValueError: print("missing", n); q = None
    f = np.zeros(len(e), "f4") if q is None else np.isin(key, q.j.values.astype("i8") * 10000 + q.k.values).astype("f4"); F.append(f); u = J & (f > 0) & (e.y.values >= 2011); print(n[:12], "hits among jumps", int(u.sum()), "x42 %.1f (t %.1f)" % tuple(100 * np.array(cm(e.x42.values[u], e.k.values[u])[:2]) * np.array([1, .01])), "others %.1f" % (100 * cm(e.x42.values[J & (f == 0) & (e.y.values >= 2011)], e.k.values[J & (f == 0) & (e.y.values >= 2011)])[0]))
jr.X = np.c_[X, np.stack(F, 1)]; P0 = X.shape[1]; z_ = dict(np.load(W / "jr.npz")); px = [ix[n] for n in ("day0", "gap", "vs", "m5", "m21", "m63", "m126", "m252", "hi52", "sd60", "trd", "lmc", "to", "lp", "pr_day0", "pr_age")]; ph_ = list(range(P0, P0 + len(F)))
for n, cs in (("price_ph", px + ph_), ("all_ph", list(range(P0)) + ph_)): z_[n] = rel(np.mean([jr.ridge(J, H, 1.01, cols=np.array(cs)) for H in (21, 42)], 0), J)
np.savez(W / "jr.tmp.npz", **z_); (W / "jr.tmp.npz").rename(W / "jr.npz"); hs = spread(e.j.values, np.minimum(ENT, T - 1), e.mc.values)
for n in ("price", "price_ph", "jr1.0", "all_ph"):
    r = z_[n]
    for c, d in ((.8, 1.1), (.5, .8), (0, .5)): u = (r >= c) & (r < d) & (hs < .015) & (e.day0.values > .05) & (e.y.values >= 2016); f = [cm(e[f"x{h}"].values[u], e.k.values[u]) for h in (21, 42)]; print(f"{n:10s} {c}-{d} n{u.sum():5d}", " ".join("%.1f(%.1f)" % (100 * q[0], q[1]) for q in f))
