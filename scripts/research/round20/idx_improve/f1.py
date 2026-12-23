from hedge import *
S = "14 profit sleeve"; f = lambda t, W, **k: fin(W, tag=t, S=S, **k); W0 = np.load(ME / "data/W0.npy")
def monthly(tag, K=15, keep=30, gate=-1.):
    x = m(tag); r = pd.DataFrame(x).rank(axis=1, ascending=False, method="first").to_numpy("float32"); day = np.isfinite(x).sum(1) >= 50; s = (r <= K) & (day & (BR > gate))[:, None]; return sleeve(np.where(s, x, np.nan).astype("float32"), (~(r <= keep) & day[:, None]).astype("uint8"), K)
def FW(tag="Fc", **k): W = np.zeros((T, N), "float32"); run([monthly(tag, **k)], start="2021-02-01", wout=W); return W
r0 = run([], W=W0, rate=RP, minw=.02)
for tag, k in (("Fc", {}), ("Fo", {}), ("Fc", dict(gate=.4)), ("Fc", dict(K=10, keep=20)), ("Fc", dict(K=20, keep=40))):
    r = run([monthly(tag, **k)], start="2021-02-01")["2021-05":]; show(f"{tag} {k}", r); print("      corr with votes, daily and weekly", round(r.corr(r0), 2), round(((1 + r).resample("W").prod() - 1).corr((1 + r0[r.index]).resample("W").prod() - 1), 2))
F_ = FW(); np.save(ME / "data/F.npy", F_); E = eventW(); q = dict(frm="2021-05", minw=.012)
f("votes", W0, frm="2021-05", minw=.02); 
for a in (.2, .33, .5): f(f"votes x{1 - a:.2f} + F x{a}", (1 - a) * W0 + a * F_, **q)
for a in (.2, .33): f(f"votes + F x{a} on top", g(W0 + a * F_, 1.), **q)
f("votes .5 F .25 E .25", .5 * W0 + .25 * F_ + .25 * E, **q); f("votes .6 F .2 E .2", .6 * W0 + .2 * F_ + .2 * E, **q); f("votes .6 F .2 E .2, x1.4", g(.6 * W0 + .2 * F_ + .2 * E, 1.4), **{**q, "minw": .017})
f("votes 1 F .3 E .3 on top", g(W0 + .3 * F_ + .3 * E, 1.), **q); r = run([], W=.5 * W0 + .25 * F_ + .25 * E, rate=RP, minw=.012)["2021-05":]; show("votes .5 F .25 E .25", r)
