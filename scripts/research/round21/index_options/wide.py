"""Hindsight check. The narrow family already knows the direction (short) and the corner (VIX low, correlation not low). Here the yearly choice is free: every corner, long or short, 2,880 versions.
Then: is the correlation key special, or does any second key do the same? And the same gate on mid-term futures."""
import io, contextlib
from calm import *
import book as K
E3 = (("2006-09", "2012"), ("2013", "2018"), ("2019", "2026")); er = lambda x: [round(sr(x.loc[a:b]), 2) for a, b in E3]
vx = P.vx.fillna(0).to_numpy("float32"); idx = P.index; S0 = idx.searchsorted(pd.Timestamp("2006-09-01"))
def fast(g, d):
    h = np.r_[0, g[:-1]] * Z; hh = np.r_[0, h[:-1]]; return d * hh * vx - (np.abs(np.diff(h, prepend=0)) * .001 + h * .0001)
cols, W, A = [], [], []
for w in WIN:
    for c in C + ("mean4",):
        rv, rc = RV[w].to_numpy(), RC[(c, w)].to_numpy()
        for vs in (-1, 1):
            for vt in (.3, .4, .5, .6, .7):
                for cs in (-1, 1):
                    for ct in (.2, .3, .4, .5, .6, .7)[:6]:
                        g = ((rv * vs > vt * vs) & (rc * cs > ct * cs)).astype("float32")
                        for d in (-1, 1): cols.append((w, c, vs, vt, cs, ct, d)); W.append((g * d).astype("float32")); A.append(fast(g, d).astype("float32"))
X = np.array(A)[:, S0:]; W = np.array(W)[:, S0:]; ix = idx[S0:]; print("versions", len(cols)); yrs = ix.year
sh = lambda M: np.where((M != 0).sum(1) > 60, M.mean(1) / np.maximum(M.std(1), 1e-9), -9)
for n in (1, 10, 29, 100, 288):
    r = np.zeros(len(ix)); w = np.zeros(len(ix)); last = None
    for y in range(2010, 2027):
        q = np.argsort(-sh(X[:, yrs < y]))[:n]; m = yrs == y; r[m] = X[q][:, m].mean(0); w[m] = W[q][:, m].mean(0); last = [cols[i] for i in q[:3]] if y in (2010, 2018, 2026) and n == 10 else last
        if n == 10 and y in (2010, 2014, 2018, 2022, 2026): print("  picks", y, [cols[i] for i in q[:3]])
    x = pd.Series(r, ix).loc["2010":]; show(f"free choice, top {n}", x); 
    if n == 29:
        G = pd.Series(w, ix).loc["2010":]; f = lambda s: K.etf(G.clip(upper=0).abs(), s); r2 = f(.5); rf = P.rf.loc["2010":]
        lo = G.clip(lower=0).shift(2).fillna(0) * .5 * P.vx.loc["2010":].fillna(0); print("   free choice as SVXY at size .5 (short side only): CAGR", round(K.cag(r2), 1), "Sharpe", round(sr(r2 - rf), 2), "2019+", round(sr((r2 - rf)["2019":]), 2), "dd", st(r2)["dd"], "worst", round(r2.min() * 100, 1), "| long side adds %/yr", round(lo.mean() * 25200, 2), "| avg short", round(G.clip(upper=0).mean(), 2), "avg long", round(G.clip(lower=0).mean(), 2)); r2.rename("ret").rename_axis("date").to_csv(H / "returns_calm_free_choice.csv")
print("second key swapped, VIX rank < .5 and key rank > .3 (mix window); Sharpe by era, share of days on")
slope = (P.VIX3M / P.VIX); alt = {"mean4 correlation": RC[("mean4", "mix")], "realised vol 21d": rk(P.rv21, "mix"), "realised vol 63d": rk((P.spx ** 2).rolling(63).mean(), "mix"), "VVIX": rk(P.VVIX, "mix"), "SKEW": rk(P.SKEW, "mix"), "VIX3M/VIX": rk(slope, "mix"), "VIX - rv21": rk(P.VIX - P.rv21, "mix"), "6m trend": rk((1 + P.spx).cumprod().pct_change(126), "mix"), "f1/VIX": rk(P.f1 / P.VIX, "mix"), "DSPX": rk(P.DSPX, "mix")}
for n, a in alt.items():
    hi = ((RV["mix"] < .5) & (a > .3)).astype(float); lo = ((RV["mix"] < .5) & (a <= .3)).astype(float); print(f"{n:20s} key not low {er(pnl(hi))} on {hi['2010':].mean():.2f} | key low {er(pnl(lo))} on {lo['2010':].mean():.2f}")
yh = pd.read_parquet(H / "data/volpx.parquet"); 
for t in ("VIXM", "VIXY"):
    y = yh[yh.t == t]["Adj Close"].pct_change().reindex(P.index); g = K.G; h = g.reindex(P.index).fillna(0).shift(2); x = (-h * (y - P.rf)).loc["2011":] - h.diff().abs().fillna(0).loc["2011":] * .0005; show(f"gate short {t} 1x", x)
