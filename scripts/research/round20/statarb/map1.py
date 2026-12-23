"""Where do residual dislocations go next? Mean hedged forward return by size of the past residual move, top 100 coins, grid every 4 hours."""
from core import *
import warnings; warnings.filterwarnings("ignore")
S = 4; g = np.arange(0, T, S)
o = L("open"); alt = np.load(D/"alt.npy"); A = np.exp(np.concatenate([[0], np.cumsum(alt)])); A = A[:T].astype(np.float32)[None]  # index level at each hour's open
B = L("beta"); U = np.repeat(uni(100), 24//S, 1); bt = np.repeat(B[0], 24//S, 1); ba = np.repeat(B[1], 24//S, 1); sg = np.repeat(L("se"), 24//S, 1)
H = [4, 24, 72, 120]; FW = {}
for h in H:
    f = fwd(o, h)[:, g]; FW[h] = (f-bt*fwd(o[BTC][None], h)[:, g]-ba*fwd(A, h)[:, g]).astype(np.float32)
del o
e = L("e"); day = g//24; y = YR[g]
rows = []
for k in [1, 4, 12, 24, 72, 120, 240]:
    z = (rsum(e, k)[:, g]/(sg*np.sqrt(k))).astype(np.float32); z[~U] = np.nan; z[:, g < k] = np.nan
    x = (rsum(e, k)[:, g]).astype(np.float32); x[~U] = np.nan
    for nm, v, ed in (("z", z, [-99, -6, -4, -2.5, -1.5, 1.5, 2.5, 4, 6, 99]), ("move", x, [-9, -.4, -.2, -.1, -.05, .05, .1, .2, .4, 9])):
        b = np.digitize(v, ed)-1
        for j in range(len(ed)-1):
            m = (b == j) & np.isfinite(v)
            for h in H:
                w = FW[h][m]; ok = np.isfinite(w); d = np.broadcast_to(day, m.shape)[m][ok]; yy = np.broadcast_to(y, m.shape)[m][ok]; w = w[ok]
                if len(w) < 50: continue
                dd = pd.Series(w).groupby(d).mean(); yr = pd.Series(w).groupby(yy).mean()
                rows.append((nm, k, f"{ed[j]}..{ed[j+1]}", j, h, len(w), len(dd), w.mean()*1e4, np.clip(w, -.5, .5).mean()*1e4, np.median(w)*1e4, dd.mean()/dd.std()*np.sqrt(len(dd)*min(1, 24/h)), " ".join(f"{v*1e4:.0f}" for v in yr)))
R = pd.DataFrame(rows, columns="kind k bin j h n days mean wmean med t years".split()); R.to_parquet(D/"map1.parquet")
for nm in ("z", "move"):
    for h in (24, 72):
        q = R[(R.kind == nm) & (R.h == h)]; print(nm, "fwd", h, "h, mean bps (t)"); q = q.assign(s=[f"{a:.0f}({b:.1f})" for a, b in zip(q["mean"], q.t)]); p = q.pivot(index="k", columns="j", values="s"); p.columns = [q[q.j == j].bin.iloc[0] for j in p.columns]; print(p.to_string())
