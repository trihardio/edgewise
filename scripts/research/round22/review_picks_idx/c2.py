"""Where the lab's higher hit rate comes from: each score alone, on the lab's pool, my results."""
from c1 import *
z = np.load(D / "scores.npz")["S"]; f = f_me; rows = {}
def three(s, y0=2015):
    s = np.where(np.isfinite(s) & np.isfinite(f) & liq, s, -np.inf); q = np.argsort(-s, 1, kind="stable")[:, :3]; o = np.isfinite(np.take_along_axis(s, q, 1)); v = np.where(o, np.take_along_axis(f, q, 1), np.nan)[yr >= y0]; a = np.isfinite(v); return f"mean {100 * v[a].mean():5.2f} up {100 * (v[a] > 0).mean():.1f}% med {100 * np.median(v[a]):.2f} years " + " ".join(f"{100 * np.nanmean(np.where(o, np.take_along_axis(f, q, 1), np.nan)[yr == y]):.1f}" for y in range(2015, 2027))
lim = lambda x: pr(np.where(liq, x, np.nan)); MY = [lim(z[k]) for k in range(6)]   # neural, vote, place, extra, top, win
for t, a in (("neural", (SCL[0], MY[0])), ("vote", (SCL[1], MY[1])), ("extra/ret", (SCL[2], MY[3])), ("top", (SCL[3], MY[4])), ("place/rank", (SCL[4], MY[2])), ("win/up", (SCL[5], MY[5]))): print(f"{t:10} lab ", three(a[0])); print(f"{'':10} mine", three(a[1]), "| corr", round(pd.DataFrame(dict(a=a[0][yr >= 2015].ravel(), b=a[1][yr >= 2015].ravel())).dropna().corr(method="spearman").iloc[0, 1], 3))
def comb(s): return np.where(liq & np.isfinite(SCL[2]) & np.isfinite(z[3]), sum((nz(x) >= .95).astype("int8") for x in s) + sum(nz(x) for x in s) / 6, np.nan)
print("all lab            ", three(comb(SCL))); print("all mine on lab pool", three(comb(MY))); print("lab neural+vote, my trees", three(comb(SCL[:2] + MY[2:]))); print("my neural+vote, lab trees", three(comb(MY[:2] + SCL[2:])))
