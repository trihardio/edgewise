"""Stage 2: size by risk, liquidity and gap risk. Base: L and N, half each."""
from ex import *; from facts import *
S = "2 size"; L0, N0 = leaders(), neural(); w = lambda s, x, **k: {**s, "wt": x, **k}
b = lambda mu=None, a=.5, mn="same", **kw: ([w(L0, a, mult=mu), w(N0, a, mult=mu if isinstance(mn, str) else mn)], kw)
def go(t, x): line(t, x[0], S, **x[1])
np.seterr(all="ignore"); go("base", b())
at_ = fact("atrp"); es = fact("es"); dn = fact("dn"); lk = fact("lock"); gp = fact("gap"); ex_ = fact("ext"); v = m("v20")
go("inverse atr, .5-1.5", b(norm(1 / at_, .5, 1.5))); go("inverse atr, .3-2", b(norm(1 / at_, .3, 2.))); go("MORE in high atr", b(norm(at_, .5, 1.5)))
go("inverse downside", b(norm(1 / es, .4, 1.6))); go("fixed 4% atr slot, max 1.5", b(np.clip(.04 / at_, 0, 1.5).astype("float32"))); go("fixed 3% atr slot, max 1.5", b(np.clip(.03 / at_, 0, 1.5).astype("float32")))
go("half if 5+ limit falls in 120d", b(np.where(dn >= 5, .5, 1.).astype("float32"))); go("skip if 5+ limit falls", b(np.where(dn >= 5, 0, 1.).astype("float32"))); go("skip if 10+ limit falls", b(np.where(dn >= 10, 0, 1.).astype("float32")))
go("skip if locked down in a year", b(np.where(lk >= 1, 0, 1.).astype("float32"))); go("half if locked down in a year", b(np.where(lk >= 1, .5, 1.).astype("float32")))
go("half if gap worse than -8%", b(np.where(gp < -.08, .5, 1.).astype("float32"))); go("half if 30%+ over ma50", b(np.where(ex_ > .3, .5, 1.).astype("float32"))); go("skip if 50%+ over ma50", b(np.where(ex_ > .5, 0, 1.).astype("float32")))
for a in (.02, .01, .005): go(f"at most {a:.1%} of daily value", b(adv=a))
for f in (3e9, 1e10): go(f"skip under Rp {f / 1e9:g} bn a day", b(np.where(v < f, 0, 1.).astype("float32")))
go("bigger in liquid (rank)", b((.5 + pd.DataFrame(np.where(m('U'), v, np.nan)).rank(axis=1, pct=True)).to_numpy("float32")))
nn, sm = m("netsm"), m("rsm"); both = (nn >= .9) & (sm >= .9) & (m("hi") >= .95)
go("both books agree: x1.5, else .75", b(np.where(both, 1.5, .75).astype("float32"))); go("both agree: x.75, else 1.25", b(np.where(both, .75, 1.25).astype("float32")))
go("L sized by neural rank", b(np.nan_to_num(np.clip(2 * nn, .2, 2)).astype("float32"), mn=None))
