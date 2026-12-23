"""Random pickers, why the chain moved, a second spread estimate, and the SPY switch rebuilt from my own facts."""
from cmp import *; import duckdb
R = panel(); i0 = a + W; z_ = np.load("data/cmp.npz"); G2 = z_["G2"]; nm = [(b, c_, H, n) for b in BANDS for c_ in (.97, .98, .99) for H in (10, 21, 42) for n in (10, 20)]; r1, C2 = chain(G2, nm)
G1, _ = grid(R, GR, a + 1, np.ones(len(a), bool)); r0, C1 = chain(G1, nm); fix = np.zeros(T)
for Y in range(2016, 2027): fix[yr == Y] = G2[[nm.index(x) for x in C1[Y]]][:, yr == Y].mean(0)
show("printed fills, but the versions the lab's fills chose", fix); print("years where the five chosen differ", {Y: len(set(C1[Y]) - set(C2[Y])) for Y in C1 if set(C1[Y]) != set(C2[Y])})
for t_, G_ in (("lab fills", G1), ("printed", G2)): print(t_, "2019 and 2020 by version of $50-300m H21", {f"{x[1]} n{x[3]}": (round(100 * (np.prod(1 + G_[k][yr == 2019]) - 1)), round(100 * (np.prod(1 + G_[k][yr == 2020]) - 1))) for k, x in enumerate(nm) if x[0] == "50-300" and x[2] == 21})
def dd(r): m = yr >= 2016; c = np.cumprod(1 + r[m]); q = 1 - c / np.maximum.accumulate(c); k = q.argmax(); return str(days[m][c[:k + 1].argmax()]), str(days[m][k]), round(100 * q[k], 1)
print("worst fall: lab fills", dd(r0), "printed", dd(r1))
# random pickers: any filing of the band, same number, same slots and costs
P = np.load(R19 / "P.npy", mmap_mode="r"); b = np.flatnonzero((mc >= 5e7) & (mc < 3e8) & (hsc < .015) & (px >= 2) & np.isfinite(GR) & (a + 3 < T)); b = b[np.array([np.isfinite(P[a[k] + 1, j[k]]) for k in b])]; rng = np.random.default_rng(1); c_ = []
share = ((GR[b] > .98).mean()); print("band filings", len(b), "share picked", round(share, 4))
for _ in range(100): q = b[rng.random(len(b)) < share]; c_.append(stats(book(R, j[q], a[q] + 1, rng.random(len(q)), hsc[q] + .0005, 21, 20)[0])["cagr"])
print("100 random pickers a year: mean", np.mean(c_).round(1), "95%", np.quantile(c_, .95).round(1), "best", np.max(c_).round(1))
# second spread estimate on the picks: Corwin-Schultz (2012) from two-day highs and lows, 60 sessions before, against the charged one
q = np.flatnonzero((GR > .98) & (mc >= 5e7) & (mc < 3e8) & (hsc < .015) & (px >= 2) & (SRC[j] == 1)); c = duckdb.connect(); c.execute("set memory_limit='500MB'; set threads=2"); c.register("w", pd.DataFrame(dict(sym=np.unique(YS[j[q]].astype(str))))); y = c.execute(f"select sym,d,h,l,c from '{R19}/yh.parquet' join w using(sym) where h>0 and l>0 and v>0 order by sym,d").df(); y["i"] = np.searchsorted(days, y.d.values.astype("datetime64[D]")); D_ = {k: v for k, v in y.groupby("sym")}; cs, k_ = [], 3 - 2 * 2 ** .5
for x in q:
    v = D_[str(YS[j[x]])]; v = v[(v.i <= a[x]) & (v.i > a[x] - 60)]
    if len(v) < 30: cs.append(np.nan); continue
    h, l, cl = (v[s].values.astype("f8") for s in "hlc"); g_ = np.maximum(cl[:-1] - h[1:], 0) + np.minimum(cl[:-1] - l[1:], 0); h2, l2 = h[1:] + g_, l[1:] + g_; be = np.log(h[:-1] / l[:-1]) ** 2 + np.log(h2 / l2) ** 2; ga = np.log(np.maximum(h[:-1], h2) / np.minimum(l[:-1], l2)) ** 2; al = (np.sqrt(2 * be) - np.sqrt(be)) / k_ - np.sqrt(ga / k_); s = 2 * (np.exp(al) - 1) / (1 + np.exp(al)); cs.append(np.maximum(s, 0).mean() / 2)
cs = np.array(cs); print("half-spread % on picks: charged mean/median", round(100 * hsc[q].mean(), 2), round(100 * np.median(hsc[q]), 2), "Corwin-Schultz (negatives as zero) mean/median", round(100 * np.nanmean(cs), 2), round(100 * np.nanmedian(cs), 2), "share of picks where it is above the charge", round(float(np.nanmean(cs > hsc[q])), 2)); hc = hsc.copy(); hc[q] = np.fmax(hsc[q], cs); k = nm.index(("50-300", .98, 21, 20)); kk = np.flatnonzero((GR > .98) & (mc >= 5e7) & (mc < 3e8) & (hsc < .015) & (px >= 2) & (W > 0)); show("simple form charged the larger of both", book(R, j[kk], i0[kk], GR[kk], hc[kk] + .0005, 21, 20)[0])
# the switch, from my own facts: breadth among $300m+ companies' latest filings, on when above its own past median, monthly, next close
A = np.load("data/ev_a.npz", allow_pickle=True); p = np.load("data/ev_p.npz"); names = list(A["names"]); ix, jj, t0, m_ = p["ix"], p["j"], p["t0"], p["mc"]; spy = p["spy"]; me = np.flatnonzero(np.r_[np.diff(days.astype("datetime64[M]").astype(int)) != 0, False]); Br = {}
for f in ("a_dsg", "a_dom", "a_dgm", "a_dea", "a_sg", "a_sues", "a_suee", "a_dca"):
    v = A["X"][ix, names.index(f)]; ok = np.isfinite(v) & (m_ >= 3e8); o = np.argsort(t0[ok], kind="stable"); J_, T_, V_ = jj[ok][o], t0[ok][o], v[ok][o] > 0; s = []
    for t in me: x, y_ = np.searchsorted(T_, t - 90), np.searchsorted(T_, t, side="right"); d = dict(zip(J_[x:y_], V_[x:y_])); s.append(np.mean(list(d.values())) if len(d) > 200 else np.nan)
    Br[f] = np.array(s)
G, nn = [], []
for f, x in Br.items():
    for form in ("level", "3m"):
        s = x if form == "level" else np.r_[[np.nan] * 3, x[3:] - x[:-3]]; w = np.ones(T); on = []
        for n_, t in enumerate(me):
            h = s[:n_][np.isfinite(s[:n_])]; on.append(1. if len(h) < 12 or not np.isfinite(s[n_]) else float(s[n_] > np.median(h))); w[t + 2:] = on[-1]
        r = w * spy + (1 - w) * TB; r[1:] -= np.abs(np.diff(w)) * .0003; G.append(r); nn.append((f, form))
G = np.array(G); show("SPY", spy); [show(f"switch {n_}", r) for n_, r in zip(nn, G) if n_[0] == "a_dsg"]; sw = np.where(yr < 2016, TB, 0); 
for Y in range(2016, 2027): h = G[:, (yr >= 2014) & (yr < Y)]; t = np.argsort(-h.mean(1) / h.std(1))[:5]; sw[yr == Y] = G[t][:, yr == Y].mean(0)
show("my switch chain best five", sw); lz = np.load(L / "timer.npz")["chain"]; show("lab switch chain", lz)
for t_, idle in (("my switch", sw), ("lab switch", lz), ("SPY always", spy)): g, _ = grid(R, GR, i0, W > 0, idle=idle); show(f"corrected chain, idle money in {t_}", chain(g, nm)[0])
