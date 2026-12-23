"""Filing-day events: every first 10-Q/10-K, facts as filed that evening, buy at the close of the next session. -> data/evt.npz (features raw, outcomes against IWM)"""
from lib import *
import sim
np.seterr(all="ignore"); f = np.load(D / "ev.npz"); j, a = f["j"], f["a"].astype(int); g = lambda k: f[k]; J = np.unique(j); c = np.searchsorted(J, j); R = np.zeros((T, len(J)), "f4"); src = arr("R")
for q, s in enumerate(J):
    r = np.nan_to_num(np.array(src[:, s])); L_ = LAST[s]
    if END[s] == 2 and L_ < T - 1: r[L_ + 1] = -.5
    R[:, q] = np.log1p(np.maximum(r, -.99))
C = np.vstack([np.zeros((1, len(J)), "f4"), np.cumsum(R, 0, dtype="f8").astype("f4")]); I = np.r_[0, np.cumsum(np.log1p(etf("IWM")))]; S = np.r_[0, np.cumsum(np.log1p(etf("SPY")))]; lastc = np.minimum(LAST[J] + 1, T - 1)
MCd = arr("MC"); Pd = arr("P"); DVd = arr("DV20"); ok = (a >= 260) & (a < T - 2) & (a <= LAST[j]); lk = lambda M_, x: np.array([M_[x_, j_] for x_, j_ in zip(x, j[ok])], "f8")
j, a, c = j[ok], a[ok], c[ok]; mc = np.array(MCd[a, j], "f8"); px = np.array(Pd[a, j], "f8"); dv = np.array(DVd[a, j], "f8")
F = {}; tr = lambda x, y: C[y + 1, c] - C[np.maximum(x, 0) + 1, c]                       # log return from close x to close y
for k, n in (("r1", 1), ("r5", 5), ("r21", 21), ("r63", 63), ("r126", 126)): F["m_" + k] = tr(a - n, a)
F["m_r12_1"] = tr(a - 252, a - 21); F["m_x5"] = F["m_r5"] - (I[a + 1] - I[a - 4]); hi = pd.DataFrame(C[1:]).rolling(252, min_periods=120).max().values; F["m_hi52"] = C[a + 1, c] - hi[a, c]; del hi; sd = pd.DataFrame(R).rolling(60, min_periods=30).std().values; F["m_sd60"] = sd[a, c]; del sd
F["m_mc"] = np.log(mc); F["m_turn"] = dv / mc; rn = lambda k: g(k)[ok].astype("f8"); ev = np.maximum(mc + rn("rDEBT") - rn("rCASH"), .1 * mc)
for k, nm in dict(ep="rNI", cfp="rCFO", sp="rREV", fcfp="rFCF", bp="rEQ", repp="rREP", divp="rDIV", issp="rISS", rdp="rRD", sbcp="rSBC", cashp="rCASH", ncav="rNCA", dep="rqdNI", debtp="rDEBT").items(): F["v_" + k] = rn(nm) / mc
F["v_gpev"] = rn("rGP") / ev; F["v_oiev"] = rn("rOI") / ev; F["v_nrep"] = (rn("rREP") - rn("rISS")) / mc
for k in f.files:
    if k not in ("j", "k", "a") and (not k.startswith("r") or k in ("roa", "rea", "rda", "rds")): F["f_" + k] = f[k][ok]
o = {}
for H in (5, 21, 63, 126):
    e0 = a + 1; e1 = np.minimum(np.minimum(e0 + H, T - 1), np.maximum(lastc[c], e0)); full = e0 + H <= T - 1; o[f"y{H}"] = np.where(full, np.exp(C[e1 + 1, c] - C[e0 + 1, c]) - np.exp(I[e1 + 1] - I[e0 + 1]), np.nan).astype("f4"); o[f"s{H}"] = np.where(full, np.exp(C[e1 + 1, c] - C[e0 + 1, c]) - np.exp(S[e1 + 1] - S[e0 + 1]), np.nan).astype("f4")
hsf = sim._hs(); m = np.clip(np.searchsorted(sim.tt, a, side="right") - 1, 0, None); u = (mc >= 5e7) & (px >= 2) & np.isfinite(mc) & np.isfinite(f["roa"][ok]); X = np.stack([np.where(np.isfinite(v), v, np.nan) for v in F.values()], 1).astype("f4")[u]
np.savez(D / "evt.npz", X=X, names=np.array(list(F)), j=j[u], a=a[u], mc=mc[u], px=px[u], dv=dv[u], hs=hsf[m, j][u], **{k: v[u] for k, v in o.items()}); print(X.shape, "by year", dict(zip(*np.unique(yr[a[u]], return_counts=True)))); print({k: round(float(np.nanmean(v[u])) * 100, 2) for k, v in o.items()})
