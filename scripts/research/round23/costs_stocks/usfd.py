"""Filing Drift fresh news: January choices of the round 22 reviewer, then the same orders in one account (usacct.c). Saves data/fd.npz for us2.py."""
import sys, pathlib, subprocess, ctypes
MY = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(MY.parents[1] / "round22/review_us_dead"))
from fdlib import *
import base as Bz
so, c = MY / "data/usacct.so", MY / "usacct.c"
if not so.exists() or so.stat().st_mtime < c.stat().st_mtime: subprocess.run(["cc", "-O2", "-shared", "-fPIC", "-o", str(so), str(c), "-lm"], check=True)
La = ctypes.CDLL(str(so)); pp = lambda a, t: np.ascontiguousarray(a, t).ctypes.data_as(ctypes.c_void_p)
def load(): R = paths("new"); E = table("new", np.load(W / "grand9_new_drop.npy")); E["age"] = age(E["j"], E["i"]); return R, E
def choices(R, E, cost=1.):
    Ms, Is = {}, {}
    for l in LIMS: Ms[l], Is[l], _ = grid(R, E, E["age"] < l, cost)
    o, v, ch = limit_chain(Ms, Is); C = {}
    for Y in range(2015, 2027): p = (yr >= 2014) & (yr < Y); C[Y] = (ch[Y], np.argsort([-sh(m[p]) for m in Ms[ch[Y]]])[:5])
    return o, v, C, Ms, Is
def orders(E, C, vers=None):
    """rows (event, version, H, n, weight) of the versions chosen for the year of the purchase; the first year's choice is used for 2014"""
    a = []
    for Y in range(2014, 2027):
        l, vs = C[max(Y, 2015)]
        for q in vs: b_, cut, H, n = VER[q]; k = np.flatnonzero(E["ok"] & (E["age"] < l) & (E["sc"] > cut) & (E["mc"] >= BANDS[b_][0]) & (E["mc"] < BANDS[b_][1]) & (yr[np.maximum(E["i"], 0)] == Y)); a.append(np.c_[k, np.full(len(k), q), np.full(len(k), H), np.full(len(k), n), np.full(len(k), 1 / n / len(vs))])
    a = np.concatenate(a); k = a[:, 0].astype(int); return a[np.lexsort((-E["sc"][k], a[:, 1], E["i"][k]))]
def acct(R, E, a, cost=1., xs=1., bs=1., oc=.001, comm=.0005, wt=None):
    """cost: all costs; xs, bs: share of the half-spread paid at the sale and at a purchase at the close (0 = closing auction); comm: per side"""
    k = a[:, 0].astype(int); eo = E["eo"][k] * (1 + oc * cost); hs = E["hc"][k] - .0005; hb = cost * (comm + hs * np.where(np.isfinite(eo), 1, bs)); hx = cost * (comm + hs * xs); r, v, c, t = (np.zeros(T) for _ in range(4)); i = E["i"][k]
    nt = La.acct(T, R.shape[1], pp(R, "f4"), len(k), pp(i, "i4"), pp(E["j"][k], "i4"), pp(eo, "f8"), pp(hb, "f8"), pp(hx, "f8"), pp(a[:, 2], "i4"), pp(a[:, 4] if wt is None else wt, "f8"), pp(a[:, 1], "i4"), pp(a[:, 3], "i4"), pp(TB, "f8"), S0, *[x.ctypes.data_as(ctypes.c_void_p) for x in (r, v, c, t)]); return r, v, c, t, nt
if __name__ == "__main__":
    R, E = load(); m = yr >= 2016; ref = {k: pd.read_csv(ME / f"returns_filing_drift_{k}_dead_in.csv").ret.values for k in ("fresh", "fresh_hedged")}
    out = {}
    for cost in (1., 2.):
        o, v, C, Ms, Is = choices(R, E, cost); h = hedged(o, v)
        if cost == 1: assert np.allclose(o[m], ref["fresh"], atol=1e-7) and np.allclose(h[0][m], ref["fresh_hedged"], atol=1e-7); print("equal to round 22's files; choices", {Y: (int(l), [VER[q] for q in vs]) for Y, (l, vs) in C.items() if Y in (2016, 2021, 2026)})
        show(f"{cost:.0f}x five pots refilled nightly, plain", o); show(f"{cost:.0f}x five pots, hedged", h[0]); a = orders(E, C); r, vv, c, t, nt = acct(R, E, a, cost); show(f"{cost:.0f}x one account, plain", r); g = hedged(r, vv); show(f"{cost:.0f}x one account, hedged", g[0]); y = 252 / m.sum()
        print(f"   trades {nt}, turnover a year {t[m].sum() * y:.1f}, spread and commission {100 * c[m].sum() * y:.1f} points, invested {vv[m].mean():.2f}, hedge choices", g[2]); np.save(MY / f"data/fd_orders_{cost:.0f}.npy", a); out |= {f"pots{cost:.0f}": h[0], f"one{cost:.0f}": g[0], f"plain{cost:.0f}": r, f"inv{cost:.0f}": vv}
        z = acct(R, E, a, 0.); show("   no costs", z[0])
        if cost == 1:
            for nm, kw in (("sale in the closing auction", dict(xs=0.)), ("sale and closing buys in the auction", dict(xs=0., bs=0.)), ("open 10 bps not worse", dict(oc=0.))): show("   " + nm, acct(R, E, a, 1., **kw)[0])
    np.savez(MY / "data/fd.npz", **out)
