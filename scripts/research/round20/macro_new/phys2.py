"""Checks on the physical book: shifted signals through the whole yearly choice, plain holding, the failed sleeve put back, funds instead of futures, more size, resampled ruin. Writes the returns files."""
from phys import *
S = sources(); sh = lambda y: B.sr(y); full = lambda **k: (lambda z: (z[0](1).sum(axis=1), z[0](2).sum(axis=1), z[1], z[2]))(build(k.pop("S", S), **k)); D = net.D.parent
y, y2, g, o = full(); y1, y12, g1, o1 = full(cap=1.0); yr = lambda q: (100 * ((1 + q).groupby(q.index.year).prod() - 1)).round(1).to_dict(); nb = lambda q: B.sr(q[q.index.year != q.groupby(q.index.year).sum().idxmax()])
pd.DataFrame({"ret": y1.round(8)}).rename_axis("date").to_csv(D / "returns_physical_book.csv"); pd.DataFrame({"ret": y.round(8)}).rename_axis("date").to_csv(D / "returns_physical_book_risk10.csv"); yc, yc2, gc, oc = full(cap=1.0, only=["crops"]); pd.DataFrame({"ret": yc.round(8)}).rename_axis("date").to_csv(D / "returns_export_crops.csv"); print("export crops alone at 1x", np.round(st(yc), 2), "2x", round(sh(yc2), 2), "no best year", round(nb(yc), 2), "since 2015", round(sh(yc["2015":]), 2), yr(yc))
print("1x", np.round(st(y1), 2), "2x costs", round(sh(y12), 2), np.round(st(y12)[0], 2), "no best year", round(nb(y1), 2), "2025-07 on", np.round(st(y1["2025-07":]), 2)); print("turnover a year, times the account", {k: round(float(w["2015":].diff().abs().sum(axis=1).mean() * 252), 1) for k, (P, w, _) in o1.items()}, "gross by sleeve", {k: round(float((w * P.G)["2015":].abs().sum(axis=1).mean()), 2) for k, (P, w, _) in o1.items()}, "net", {k: round(float(w["2015":].sum(axis=1).mean()), 2) for k, (P, w, _) in o1.items()})
w = pd.concat({k: v[1] for k, v in o1.items()}, axis=1); c = pd.concat({k: (v[1] * v[0].R).loc["1998":].sum() for k, v in o1.items()}); print("gross gain by market", (100 * c).round(0).to_dict()); wk = y1.resample("W").sum(); print("weeks up", round((wk > 0).mean(), 3), "months up", round((y1.resample("ME").sum() > 0).mean(), 3))
# plain holding of everything the book can touch, same risk
L = {}
for k, (P, V, a) in S.items(): L[k] = (P.R / P.V).mean(axis=1)[f"{a}":]
h = pd.concat(L, axis=1).mean(axis=1); print("hold it all, equal risk", round(sh(h), 2), "since 2015", round(sh(h["2015":]), 2), "corr with book", round(y.corr(h), 2))
# shifted signals, whole procedure again
rng = np.random.default_rng(7); R = []
for i in range(60):
    T = {}
    for k, (P, V, a) in S.items():
        first = min(f.first_valid_index() for f in V.values() if f.notna().any().any()); n = len(P.R.loc[first:]); s = int(rng.integers(260, n - 260)); q = {}
        for v, f in V.items(): x = f.loc[first:]; q[v] = pd.DataFrame(np.roll(x.to_numpy(float), s, axis=0), x.index, x.columns).reindex(P.R.index)
        T[k] = (P, q, a)
    u = build(T)[0](1).sum(axis=1); R.append((sh(u), sh(u["2015":])))
R = np.array(R); print("shifted signals, full choice again, 60 times: median", np.round(np.median(R, axis=0), 2), "95%", np.round(np.percentile(R, 95, axis=0), 2), "best", np.round(R.max(axis=0), 2), "real", round(sh(y), 2), round(sh(y["2015":]), 2), "share as good", (R >= [sh(y), sh(y["2015":])]).mean(axis=0), flush=True)
# the sleeve that failed, put back
import t_lme as LM
q = full(S={**S, "lme": (LM.P, LM.SV, 2012)}); print("with the LME sleeve that failed", np.round(st(q[0]), 2), "2x", round(sh(q[1]), 2))
# funds only: crops through three grain funds, gas through UNG
yv = pd.read_parquet(net.D / "yf.parquet"); K = {"CORN": "CORN", "SOYBEAN": "SOYB", "WHEAT": "WEAT"}; r = pd.DataFrame({k: yv[f"{t}|Close"].dropna().pct_change(fill_method=None) for k, t in K.items()}).dropna(how="all"); PF = Panel(r, r.ewm(span=60, min_periods=40).std().shift(1), r * 0 + .0008, pd.Series(0.0, r.columns)); PF.F = pd.Series(.015, r.columns)
V = {k: (f[list(K)] * 8 / 3).reindex(r.index) for k, f in S["crops"][1].items()}; q = full(S={"etf": (PF, V, 2015)}); fu = (S["crops"][0]); PU = Panel(fu.R[list(K)], fu.V[list(K)], fu.C[list(K)], fu.RY[list(K)]); q2 = full(S={"fut": (PU, {k: f[list(K)] * 8 / 3 for k, f in S["crops"][1].items()}, 2015)}); print("three grain funds 2015 on", np.round(st(q[0]), 2), "the same three futures", np.round(st(q2[0]), 2))
# size
rows = []; m = y.groupby(y.index.to_period("M")).apply(lambda s: (1 + s).prod() - 1).to_numpy()
for t in (.10, .20, .30):
    z = full(tgt=t)[0]; ix = rng.integers(0, len(z) - 21, (4000, 60)); a = z.to_numpy(); lg = np.array([np.log1p(np.concatenate([a[i:i + 21] for i in row])).cumsum() for row in ix[:1500]]); dd = lg - np.maximum.accumulate(np.c_[np.zeros(len(lg)), lg], axis=1)[:, 1:]; rows.append([t, *st(z), round(100 * float((lg.min(axis=1) < np.log(.5)).mean()), 1), round(100 * float((dd.min(axis=1) < np.log(.5)).mean()), 1)])
print(pd.DataFrame(rows, columns="risk CAGR vol SR DD half_of_start% halved_from_top%".split()).round(2).to_string(index=False)); print("by year 1x", yr(y1)); print("by year 10% risk", yr(y)); wt = pd.concat({k: v[1] for k, v in o1.items()}, axis=1).loc[y1.index[0]:]; wt.round(5).to_parquet(net.D / "phys_weights.parquet"); print("positions now", {k: v for k, v in wt.ffill(limit=3).iloc[-1].round(3).to_dict().items() if abs(v) > .002})
