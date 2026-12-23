"""Trade twins back together: pairs with 14-day hourly correlation above a bar, picked weekly; enter when the log ratio is x% from its mean of the last n hours."""
from core import *
from grid import st, yrs, log
W = pd.read_parquet(D/"twins.parquet"); O = np.log(L("open")).astype(np.float64); r = L("r"); FU = np.nan_to_num(L("fund")); cls = C.cls.to_numpy(); W = W[(cls[W.i] != "meme") & (cls[W.j] != "meme")]
for cm in (.93, .95):
    for n in (24, 72, 168):
        for x in (.015, .025, .04):
            for mh in (48, 168):
                pnl = np.zeros(T+400); tr = []; free = {}
                for a in W[W.c >= cm].itertuples():
                    t0 = a.d*24; i, j = a.i, a.j; s = O[i, t0-n:t0+168]-O[j, t0-n:t0+168]
                    if len(s) < n+168: continue
                    cs = np.cumsum(np.nan_to_num(s)); mu = (cs[n-1:-1]-np.append(0, cs[:-n-1]))/n; z = s[n:]-mu    # mean of the n opens before; decision and trade at this open: signal uses the open itself
                    hit = np.flatnonzero(np.abs(z[:-1]) >= x)
                    for q in hit:
                        t = t0+q+1
                        if free.get((i, j), 0) > t: continue
                        sg = -np.sign(z[q]); p = O[i, t:t+mh+1]-O[j, t:t+mh+1]
                        if len(p) < mh+1 or not np.isfinite(p).all(): continue
                        k = np.flatnonzero(sg*(p-mu[q]) >= 0); e = min(int(k[0])+1, mh) if len(k) else mh
                        g = sg*np.diff(p[:e+1]); g -= sg*(FU[i, t+1:t+e+1]-FU[j, t+1:t+e+1]); co = COST[i]+COST[j]; g[0] -= co; g[-1] -= co; pnl[t:t+e] += g*.05; free[(i, j)] = t+e; tr.append((t, g.sum()))
                if len(tr) < 50: continue
                d = pnl[:T].reshape(-1, 24).sum(1); q = pd.DataFrame(tr, columns=["t", "r"]); c, sr, dd = st(d[60:]); v = f"corr>{cm} mean{n}h x{x*100:.1f}% hold<={mh}"; y = " ".join(f"{str(b)[2:]}:{w.mean()*1e4:.0f}" for b, w in q.r.groupby(YR[q.t])); log([("twins", v, "", round(c, 2), round(sr, 2), round(dd, 1), len(q), f"{q.r.mean()*1e4:.0f}bp/trade | {y}")]); print(v, len(q), f"net {q.r.mean()*1e4:.0f}bp win {(q.r > 0).mean()*100:.0f}% SR {sr:.2f} | {y}")
