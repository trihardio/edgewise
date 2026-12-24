"""Claim 2, blind: Report Day on my own scores; the evening prices from the raw minute files; variants on when a late report can be read."""
from base import *; import sys; sys.path.insert(0, str(RV.parent))
def rank250(v, t):
    o = np.full(len(v), np.nan); k = np.flatnonzero(np.isfinite(v)); k = k[np.argsort(t[k], kind="stable")]; tt, vv = t[k], v[k]
    for d in np.unique(tt):
        a_, b_, c_ = np.searchsorted(tt, d - 250), np.searchsorted(tt, d), np.searchsorted(tt, d, side="right"); w = np.sort(vv[a_:b_])
        if len(w) > 500: o[k[b_:c_]] = np.searchsorted(w, vv[b_:c_]) / len(w)
    return o
p, sel, D = np.load(RV / "ev.npz"), np.load(RV / "sel.npz"), np.load(H_ / "data/day.npz"); u = np.load(RV / "scores.npz")["u"]; g_ = lambda k: p[k][u]
f0, e0, eo, j, mc, lp = (g_(k) for k in ("f0", "e0", "eo", "j", "mc", "lp")); hs = sel["ch"]; ag = age(j, f0); g = sel["GR"]; s = rank250(rank250(D["tree"], f0) + rank250(D["lin"], f0), f0); zz = rank250(s + g, f0)
ev = pd.read_parquet(H_ / "data/eve.parquet").set_index("e"); full = lambda c, f=np.nan: ev[c].reindex(np.arange(len(u))).values.astype("f8")
p15, k15, mn, pc, po, pbef = (full(c) for c in ("p15", "k15", "mn", "pc", "po", "pbef")); eve = ev.eve.reindex(np.arange(len(u))).fillna(False).values.astype(bool); hasev = full("hasev") == 1
Px = np.load(UF / "P.npy", mmap_mode="r"); R = np.load(UF / "R.npy", mmap_mode="r"); ok = (e0 == f0) & np.isfinite(eo) & (f0 < T); r1 = np.array([R[t, q] if t < T else np.nan for t, q in zip(np.minimum(f0, T - 1), j)])   # close to close on the day
oc = np.where(ok, 1 / eo - 1, np.nan); on = (1 + r1) * eo - 1        # opening to close, overnight gap
# evening price against the close: minute close of the evening before is in the same file and scale: pbef (last print before acceptance) or 15:55-16:00
e2c = np.where(np.isfinite(p15) & np.isfinite(po) & ok, po / p15 * (1 + oc) - 1, np.nan); up = np.where(np.isfinite(pbef), p15 / pbef - 1, np.nan)     # evening print to opening in minute prices, then the table's opening to close
base = (mc >= 5e8) & (hs < .005) & (lp >= 2) & (ag < 3) & ok & np.isfinite(zz) & (yr[np.minimum(f0, T - 1)] >= 2014)
S = dict(z=zz, g=g, s=s)
mi = lambda v: f"{100 * np.nanmean(v):+.2f}% (n {np.isfinite(v).sum()}, t {np.nanmean(v) / np.nanstd(v) * np.isfinite(v).sum() ** .5:.1f})"
def book(score, cut, upc, n, mode="lab", cost=1., extra=.001, need=None, d30=False):
    """mode lab: every evening report; read: accepted after 17:30 waits for the opening; open: no evening purchases"""
    k = np.flatnonzero(base & (score > cut) & (True if need is None else need)); e = eve[k] & np.isfinite(e2c[k]) & (mode != "open") & ((mn[k] < 1050) if mode == "read" else True)
    r = TB.copy(); tr = []; order = np.lexsort((np.where(e, k15[k], 0), np.where(e, 0, 1) * 1., f0[k])); used, last = 0, -1
    ko = k[~e]; ko = ko[np.lexsort((-score[ko], f0[ko]))]; ke = k[e]; ke = ke[np.lexsort((-score[ke], k15[ke], f0[ke]))]; cnt = np.zeros(T, int)
    for arr, isE in ((ke, 1), (ko, 0)):
        for q in arr:
            t = f0[q]
            if cnt[t] >= n: continue
            if isE:
                if upc is not None and not up[q] >= upc: continue
                x = (1 + e2c[q]) * (1 - cost * (4 * hs[q] + .001)) - 1
            else: x = (1 + oc[q]) * (1 - cost * (2 * hs[q] + .001 + extra)) - 1
            cnt[t] += 1; r[t] += x / n; tr.append((q, x, isE))
    return r, tr
VR = [(a_, c, w, n) for a_ in "zgs" for c in (.90, .95, .98) for w in (None, 0., .02) for n in (5, 10, 20)]
def chain20(M, top=20):
    o = TB.copy(); C = {}
    for Y in range(2016, 2027): m = (yr >= 2014) & (yr < Y); C[Y] = np.argsort([-sh((x - TB)[m]) for x in M])[:top]; o[yr == Y] = M[C[Y]][:, yr == Y].mean(0)
    return o
def run(nm, mode, **k):
    M = np.array([book(S[a_], c, w, n, mode, **k)[0] for a_, c, w, n in VR]); o = chain20(M); show(nm, o); return o
def simple(nm, mode, **k):
    r, tr = book(zz, .95, None, 5, mode, **k); x = np.array([a_[1] for a_ in tr]); q = np.array([a_[0] for a_ in tr]); e = np.array([a_[2] for a_ in tr]) == 1; m = yr[f0[q]] >= 2016; show(nm + " simple", r); print(f"    trades {m.sum()} days {len(np.unique(f0[q][m]))} win {(x[m] > 0).mean():.2f} net mean {100 * x[m].mean():+.2f}% | evening {(e & m).sum()} {100 * x[e & m].mean() if (e & m).any() else 0:+.2f}% | opening {(~e & m).sum()} {100 * x[~e & m].mean():+.2f}%")
    return r, q, x, e
if __name__ == "__main__":
    print("candidates over .95", (base & (zz > .95)).sum(), "of these evening with a print", (base & (zz > .95) & eve & np.isfinite(e2c)).sum()); b95 = base & (zz > .95) & (yr[np.minimum(f0, T - 1)] >= 2016)
    for nm, w in (("all", b95), ("evening reports with evening bars", b95 & eve & hasev), ("evening reports, bars of the day only or none", b95 & eve & ~hasev), ("with any bars", b95 & np.isfinite(po)), ("no bars", b95 & ~np.isfinite(po)), ("morning reports", b95 & ~eve), ("accepted after 17:30", b95 & eve & (mn >= 1050))): print(f"  opening to close before costs, {nm}: {mi(oc[w])}; night before {mi(on[w])}")
    q = b95 & np.isfinite(e2c); print("  evening print to close", mi(e2c[q]), "| before 17:30", mi(e2c[q & (mn < 1050)]), "| after", mi(e2c[q & (mn >= 1050)]))
    out = {}
    for nm, mode, k in (("claimed rule", "lab", {}), ("late reports wait for the opening", "read", {}), ("opening only", "open", {}), ("late wait, 2x costs", "read", dict(cost=2.)), ("claimed, 2x costs", "lab", dict(cost=2.)), ("only names with minute bars, claimed rule", "lab", dict(need=np.isfinite(po)))): out[nm] = run(nm, mode, **k); simple(nm, mode, **k)
    np.savez(H_ / "data/rd1.npz", **{k.replace(" ", "_").replace(",", ""): v for k, v in out.items()}, zz=zz, s=s, g=g)
