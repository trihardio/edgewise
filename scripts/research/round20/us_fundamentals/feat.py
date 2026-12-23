"""Rows (month, issuer) of the tradable universe with every feature as a rank in [-1, 1] within its month -> data/rows.npz. Missing = 0 (the middle)."""
from lib import *
b = np.load(D / "base.npz"); f = np.load(D / "fac.npz"); keep = f["keep"]; tt = b["t"]; M = len(tt); B = {k: b[k][:, keep] for k in b.files if k != "t"}; G = lambda k: f[k]
np.seterr(all="ignore"); mc = B["mc"].astype("f8"); ev = np.maximum(mc + G("rDEBT") - G("rCASH"), .1 * mc); F = {}
for k in ("iss3", "iss12", "iss24", "iss36", "iss60", "r1", "r3", "r6", "r12_1", "r36", "hi52", "sd60", "sd250", "mc", "age", "hs"): F["m_" + k] = B[k]
F["m_turn"] = B["dv"] / mc
for k, nm in dict(ep="rNI", cfp="rCFO", sp="rREV", fcfp="rFCF", bp="rEQ", repp="rREP", divp="rDIV", issp="rISS", rdp="rRD", sbcp="rSBC", cashp="rCASH", ncav="rNCA", dep="rqdNI", debtp="rDEBT").items(): F["v_" + k] = G(nm) / mc
F["v_gpev"] = G("rGP") / ev; F["v_oiev"] = G("rOI") / ev; F["v_cfev"] = G("rCFO") / ev; F["v_spev"] = G("rREV") / ev; F["v_npay"] = (G("rREP") + G("rDIV") - G("rISS")) / mc; F["v_nrep"] = (G("rREP") - G("rISS")) / mc
for k in f.files:
    if k != "keep" and not k.startswith("r") or k in ("roa", "rea", "rda", "rds", "rsNI", "rsEQ"): F["f_" + k] = G(k)
U = (B["p"] >= 2) & (mc >= 5e7) & (B["stale"] <= 3) & (B["n60"] > 30) & np.isfinite(G("roa")) & (yr[tt] >= 2011)[:, None]          # no upper size limit: bands are cut later
mi, ji = np.nonzero(U); names = list(F); X = np.zeros((len(mi), len(names)), "f2"); miss = {}; st = np.r_[np.flatnonzero(np.r_[True, mi[1:] != mi[:-1]]), len(mi)]
for q, k in enumerate(names):
    v = np.asarray(F[k], "f4")[mi, ji]; miss[k] = float(np.isfinite(v).mean())
    for a, e in zip(st[:-1], st[1:]):
        x = v[a:e]; h = np.isfinite(x)
        if h.sum() < 50: continue
        r = pd.Series(x[h]).rank().values; X[a:e, q][h] = 2 * (r - .5) / h.sum() - 1
fw = np.nan_to_num(np.clip(B["fwd"], -1, 10)); Y = {}
for H in (1, 3, 6, 12):
    g = np.ones(fw.shape)
    for h in range(H): g[:M - h] *= 1 + fw[h:]
    g[M - H:] = np.nan; Y[f"y{H}"] = (g - 1)[mi, ji].astype("f4")          # the last months have no full window
np.savez(D / "rows.npz", mi=mi.astype("i2"), j=keep[ji].astype("i4"), X=X, names=np.array(names), mc=mc[mi, ji].astype("f4"), **Y)
print(X.shape, len(names), "features;", "rows a month", {int(yr[tt[m]]): int((mi == m).sum()) for m in range(12, M, 24)}); print({k: round(v, 2) for k, v in miss.items() if v < .75})
