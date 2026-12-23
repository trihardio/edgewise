"""Stage 6: cap a grown winner, slow filling, shock brake, size of new buys by breadth, other sleeves. Base: L and N half each, idle in bills."""
from ex import *; from facts import *; from parkd import parked
np.seterr(all="ignore"); S = "6 more"; L0, N0 = leaders(), neural(); w = lambda s, x, **k: {**s, "wt": x, **k}; B = [w(L0, .5), w(N0, .5)]; rp = parked()["rp"]; kw = dict(rate=rp); br = np.nan_to_num(m("br")); ew = pd.Series(fact("ewr")).fillna(0)
line("base + bills", B, S, **kw)
for c in (.12, .15, .2, .25, .3): line(f"cut a stock back to {c:.0%}", B, S, wcap=c, **kw)
for n in (1, 2, 3): line(f"at most {n} new names a day and book", B, S, maxnew=n, **kw)
Nd = neural(); r = RK["netsm"]
with np.errstate(invalid="ignore"): Nd = {**N0, "score": np.where((r <= 10) & (m("br") > .4)[:, None], m("netsm"), np.nan).astype("float32"), "wt": .5}
line("N buys any day", [w(L0, .5), Nd], S, **kw)
for n in (1, 2): line(f"N buys any day, {n} new a day", [w(L0, .5), Nd], S, maxnew=n, **kw)
for c in (.4, .5, .6, .7): line(f"skip if 60d corr over {c} (other stock)", B, S, cmax=c, **kw)
for d, x in ((3, -.06), (3, -.08), (5, -.08), (1, -.04)):
    hit = (ew.rolling(d).sum() < x).rolling(10).max().fillna(0).to_numpy()
    for y in (.5, 0.): line(f"market {x:.0%} in {d}d: at most {y:.0%} for 10d", B, S, expo=np.where(hit > 0, y, 1.), trim=1, **kw)
ld = pd.Series((np.asarray(m("r")) <= -.065).astype(float)[:, :].sum(1) / np.maximum(np.asarray(m("tr")).sum(1), 1)); hit = (ld > .08).rolling(10).max().to_numpy(); line("8% of stocks fell 6.5%+: 50% for 10d", B, S, expo=np.where(hit > 0, .5, 1.), trim=1, **kw)
for lo, sl in ((.5, 2.5), (.3, 3.), (.5, 4.)): mu = np.broadcast_to(np.clip(lo + sl * (br - .4), lo, 1.5)[:, None], (T, N)).astype("float32"); line(f"new buys x({lo}+{sl}(breadth-.4)), max 1.5", [w(L0, .5, mult=mu), w(N0, .5, mult=mu)], S, **kw)
S = "7 sleeves"; N3, Tr = neural("netsm", 3, 4., -1.), trend("mom")
line("+N3 at .15", [w(L0, .425), w(N0, .425), w(N3, .15)], S, **kw); line("L N N3 thirds", [w(L0, 1/3), w(N0, 1/3), w(N3, 1/3)], S, **kw); line("L .5 N3 .5", [w(L0, .5), w(N3, .5)], S, **kw); line("N3 gated .2", [w(L0, .4), w(N0, .4), w(neural("netsm", 3), .2)], S, **kw)
line("L N N3 thirds, cut at 20%", [w(L0, 1/3), w(N0, 1/3), w(N3, 1/3)], S, wcap=.2, **kw)
