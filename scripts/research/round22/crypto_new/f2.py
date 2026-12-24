"""Forced-Side Book with positions held as sold (14 daily sleeves, each kept 14 days, nothing resized for free), stops, delays, and leave-outs."""
from g2 import *
from f1 import rep
sys.path.insert(0, str(RS / "round21/calm_coins")); import lib as CL
PP = CL.perps(); off = PP.idx.tz_localize(None).searchsorted(P.idx[0]) if PP.idx.tz is not None else PP.idx.searchsorted(P.idx[0])
for k in ("o", "h", "c", "qv", "fp", "ret", "med", "age"): setattr(PP, k, getattr(PP, k)[off:])
PP.idx = PP.idx[off:]; m = P.idx >= pd.Timestamp("2023-11-01")
def sig(n=14): o = O.rolling(n, min_periods=1).mean().where(lambda v: v > 1e4); return -P.fact((L.rolling(n, min_periods=7).sum() - S.rolling(n, min_periods=7).sum()) / o)
def one(F, U, how="fifth"): return sleeves(F, U, 1, how)
def eqret(res): e = np.asarray(res[0] if isinstance(res, tuple) else res, float); return e
if __name__ == "__main__":
    F = sum(np.nan_to_num(z(sig(n))) for n in (7, 14, 30)) / 3; F[np.isnan(sig(14)) | ~U] = np.nan; W = one(F, U)
    for nm, kw in (("held as sold, 14 sleeves", {}), ("  short stop +50%", dict(stop=.5)), ("  short trimmed at 1.5x", dict(trim=1.5)), ("  2x costs", dict(k=2.0)), ("  2x costs, trimmed", dict(k=2.0, trim=1.5))):
        r = CL.run(PP, W, H=14, K=14, **kw); y = eqret(r); y = y[m] if len(y) == len(m) else y; 
        if abs(np.nanmean(y)) > .2: y = np.concatenate([[0], y[1:] / y[:-1] - 1])
        rep(pd.Series(y, P.idx[m]), nm)
    n1, g, tn = book(P, sleeves(F, U, 14)); rep(pd.Series(n1[m], P.idx[m]), "resized daily (the fast tester)")
    for nm, u in (("top 50 coins", P.uni(50)), ("ranks 51-200", P.uni(200) & ~P.uni(50)), ("no memes", P.uni(100, memes=False)), ("not in Gate top OI third", None)):
        if u is None: continue
        G = sum(np.nan_to_num(np.where(np.isnan(q := sig(n)), 0, z(q, u))) for n in (7, 14, 30)) / 3; G[np.isnan(sig(14)) | ~u] = np.nan; n1, *_ = book(P, sleeves(G, u, 14)); rep(pd.Series(n1[m], P.idx[m]), nm)
    W14 = sleeves(F, U, 14); pc = (W14 * P.net)[m].sum(0); top = np.argsort(-pc)[:5]; print("best coins", [(P.cols[i], round(float(pc[i] * 100), 1)) for i in top], "sum all", round(float(pc.sum() * 100), 1)); G = F.copy(); G[:, top] = np.nan; n1, *_ = book(P, sleeves(G, U, 14)); rep(pd.Series(n1[m], P.idx[m]), "without its 5 best coins")
