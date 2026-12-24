"""Filing Drift books for this review. The simulator, the 54 versions, the January choice and the IWM hedge are those of review_us_books_2/base.py; only the table, the scores and the price paths change."""
import sys; from pathlib import Path; sys.dont_write_bytecode = True
ME = Path(__file__).resolve().parent; W = ME / "data"; sys.path.insert(0, str(ME.parent / "review_us_books_2")); from base import *
A_ = np.load(RV / "attack.npz"); LA = {k[2:]: A_[k] for k in A_.files if k.startswith("L_")}; G0 = A_["G"]; NL = len(np.load(RS / "round21/filing_drift_2/data/sc_qo_full3.npz")["grand"]); FAR = int(1e9)
def live_rows(sl):
    """the paper book's own rows (table, live score) with fills on real prints, as review_us_books_2/fd1.py"""
    P, DV = (np.load(UF / f"{k}.npy", mmap_mode="r") for k in ("P", "DV")); L = {k: v[sl] for k, v in LA.items()}; j = L["j"].astype(int); s = L["a"].astype(int) + 1; i, eo = np.full(len(s), -1), np.full(len(s), np.nan)
    for w in (3, 2, 1, 0): t = np.minimum(s + w, T - 1); ok = np.isfinite(P[t, j]) & ~((DV[t, j] == 0) & (SRC[j] == 1)) & (s + w < T); i = np.where(ok, t, i); eo = np.where(ok, np.where((w == 0) & L["opn"], 1 / np.maximum(L["g0"], 1e-9), np.nan), eo)
    g = G0[sl]; return dict(i=i, j=j, eo=eo, hc=L["hs"].astype("f8") + .0005, sc=g, mc=L["mc"], ok=(L["px"] >= 2) & (L["hs"] < .015) & (i >= 0) & np.isfinite(g), a=L["a"].astype(int), a0=L["a0"].astype(int))
def rel(p, a):
    """share of the previous 250 sessions' scores below this one (lab's rule: at least 800 scores)"""
    o = np.full(len(p), np.nan, "f4"); s = np.argsort(a, kind="stable"); A, Q = a[s], p[s]
    for x in np.unique(A[np.isfinite(Q)]):
        i, h = np.searchsorted(A, x - 250), np.searchsorted(A, x); w = np.sort(Q[i:h][np.isfinite(Q[i:h])]); z = slice(h, np.searchsorted(A, x, side="right"))
        if len(w) > 800: o[s[z]] = np.searchsorted(w, Q[z]) / len(w)
    return o
def grand(mode, facts, sfx=""):
    f = W / f"grand_{mode}_{facts}{sfx}.npy"
    if f.exists(): return np.load(f)
    a = pd.read_parquet(W / f"E_{mode}.parquet", columns=["a"]).a.values; r = []
    for h in (10, 21, 42): s = np.load(W / f"sc_{mode}_{facts}_{h}{sfx}.npz"); r += [rel(s[k], a) for k in s.files]
    r = np.stack(r); g = rel(np.where(np.isfinite(r).all(0), r.sum(0), np.nan), a); np.save(f, g); return g
def table(mode, g):
    e = pd.read_parquet(W / f"E_{mode}.parquet"); u = live_rows(slice(NL, None)); q = dict(i=e.e0.values, j=e.j.values, eo=e.eo.values, hc=e.hsc.values + .0005, sc=np.asarray(g, "f8"), mc=e.mc.values, ok=((e.px >= 2) & (e.hsc < .015) & (e.e0 >= 0)).values & np.isfinite(g), a=e.a.values, a0=e.a0.values)
    return {k: np.r_[q[k], u[k]] for k in q}
def paths(mode): return np.ascontiguousarray(np.load(W / f"Rs_{mode}.npy", mmap_mode="r"))
LIMS = (99, 2, 3, 4, 6, 11)
def books(R, E, tag, cost=1., out=None, quiet=False):
    """plain and hedged, as on paper and fresh news only (limit chosen each January)"""
    if "age" not in E: E["age"] = age(E["j"] % N if (E["j"] >= N).any() and "j0" not in E else E.get("j0", E["j"]), E["i"])
    Ms, Is, TR = {}, {}, {}
    for l in LIMS: Ms[l], Is[l], TR[l] = grid(R, E, E["age"] < l, cost)
    C0 = pick(Ms[99]); r0, v0 = chain(Ms[99], C0), chain(Is[99], C0); rL, vL, ch = limit_chain(Ms, Is); h0, hL = hedged(r0, v0)[0], hedged(rL, vL)[0]; o = dict(paper=r0, paper_hedged=h0, fresh=rL, fresh_hedged=hL)
    if not quiet: [show(f"{tag:34s} {k:13s}", x) for k, x in o.items()]
    if out is not None: out |= {f"{tag}|{k}": x for k, x in o.items()}
    return o, TR, ch
