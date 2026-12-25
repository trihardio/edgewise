"""Claim 1: do flagged stocks lag at all (calendar time, no book)? Rescue over all 144 versions on both tables. Three books pooled, refilled nightly and once a year."""
import sys, pathlib, ctypes, warnings; sys.dont_write_bytecode = True; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
W = pathlib.Path(__file__).resolve().parent; RR = W.parents[1]; A, B = pd.Timestamp("2019-07-01"), pd.Timestamp("2026-12-21")
def st(r): e = (1 + r).cumprod(); return 100 * (e.iloc[-1] ** (242 / len(r)) - 1), r.mean() / r.std() * 242 ** .5, -100 * (e / np.maximum(e.cummax(), 1) - 1).min()
def show(n, q, r): d = r - q; print(f"{n:24s} {st(q)[0]:.1f} to {st(r)[0]:.1f} Sh {st(q)[1]:.2f} to {st(r)[1]:.2f} fall {st(q)[2]:.1f} to {st(r)[2]:.1f} t {d.mean() / d.std() * len(d) ** .5:+.1f} |", " ".join(f"{100 * u:+.1f}" for u in d.groupby(d.index.year).sum()), flush=True)
sys.path.insert(0, str(RR / "round19/review_rescue_stocks")); import book as K
F = pd.read_parquet(W / "data/flag.parquet"); import itertools
for tab, root in (("old", RR), ("new", RR / "round22/idx_dead/data/mirror/new/scripts/research")):
    z = np.load(root / "round19/review_rescue_stocks/data/splice.npz"); D = {k: z[k] for k in z.files}; days = pd.DatetimeIndex(D["days"]); names = [str(c)[-4:] for c in D["names"]]
    S = np.load(root / "round19/review_rescue_stocks/data/sig.npz")["S"].any(0); Ft = K.features(D, state=False, breadth=0); v = F.reindex(columns=names, fill_value=False).reindex(days, method="ffill", fill_value=False).to_numpy(bool)
    for k in ("mom", "calm"): Ft[k] = np.where(S & Ft["cand"], Ft[k], np.nan).astype(np.float32)
    pr = K.pr if hasattr(K, "pr") else (lambda x: pd.DataFrame(x).rank(axis=1, pct=True).to_numpy(np.float32)); Ft["sum"] = pr(Ft["mom"]) + pr(Ft["calm"]); G = dict(Ft)
    for k in ("mom", "calm", "sum"): G[k] = np.where(v, np.nan, Ft[k]).astype(np.float32)
    for k in ("s100", "s200", "hh"): G[k] = np.where(v, 1e12, Ft[k]).astype(np.float32)
    if tab == "new":            # calendar time, repaired table, list of the evening before
        r = pd.DataFrame(D["C"]).pct_change(fill_method=None).to_numpy(); q = (Ft["V20"] >= 1.5e9) & D["tr"].astype(bool); q1, v1 = np.vstack([q[:1] * False, q[:-1]]), np.vstack([v[:1] * False, v[:-1]]); lag2 = np.vstack([v1[:1] * False, v1[:-1]]); r = np.clip(np.nan_to_num(r), -.4, .4); m = lambda k: pd.Series(np.nan_to_num((r * k).sum(1) / np.maximum(k.sum(1), 1)), days)[A:B]
        a, b, c = m(q1 & v1), m(q1 & ~v1), m(q1 & lag2); show("liquid, not v flagged", b, a); show("not v flagged one day on", b, c)
    t1 = days.searchsorted(A); X = {}
    for w in K.VERS: X["b|" + str(w)] = K.run(D, Ft, w, t1)[0]; X["f|" + str(w)] = K.run(D, G, w, t1)[0]
    X = pd.DataFrame(X, days).loc[days[t1 - 1]:B].pct_change().iloc[1:].fillna(0); bb, ff = X[[c for c in X if c[0] == "b"]], X[[c for c in X if c[0] == "f"]]; show(f"Rescue mean of 144 {tab}", bb.mean(axis=1), ff.mean(axis=1))
    g = np.array([st(ff[c])[0] - st(bb["b" + c[1:]])[0] for c in ff]); s = np.array([st(ff[c])[1] - st(bb["b" + c[1:]])[1] for c in ff]); print("   versions helped", (g > 0).mean().round(2), "median gain", np.median(g).round(1), "median Sharpe gain", np.median(s).round(2))
R = {b: pd.read_parquet(W / f"data/bk_{b}.parquet") for b in ("rescue_old", "rescue_new", "events_old", "opener_old")}; ix = R["rescue_old"].index
def pool(res, c, yearly=False):
    P = pd.DataFrame({b: R[b][c if not (b == res and c + " avg" in R[b]) else c + " avg"].reindex(ix).fillna(0) for b in (res, "events_old", "opener_old")})
    if not yearly: return P.mean(axis=1)
    e = P.groupby(P.index.year).transform(lambda x: (1 + x).cumprod()); s = e.mean(axis=1); p = s.groupby(s.index.year).shift(1).fillna(1); return s / p - 1
print("active days of the Event Book by year", (R["events_old"].base.abs() > 0).groupby(R["events_old"].index.year).sum().to_dict())
for res in ("rescue_old", "rescue_new"):
    for y in (False, True):
        show(f"pool {res[7:]} mine yr={y}", pool(res, "base", y), pool(res, "flag", y))
    show(f"pool {res[7:]} no 2022", pool(res, "base").drop(ix[ix.year == 2022]), pool(res, "flag").drop(ix[ix.year == 2022]))
    show(f"pool {res[7:]} lab nosell", pool(res, "base"), pool(res, "lab flag nosell")); show(f"pool {res[7:]} 2x", pool(res, "base2"), pool(res, "flag2")); show(f"pool {res[7:]} to 2020", pool(res, "base")[:"2020"], pool(res, "flag")[:"2020"]); show(f"pool {res[7:]} on live", pool(res, "live")["2021":], pool(res, "live+flag")["2021":])
    t = np.array([st(pool(res, f"twin{k}")) for k in range(100)]); z, b0 = st(pool(res, "flag")), st(pool(res, "base")); print("   twins mean gain", (t[:, 0].mean() - b0[0]).round(1), "95%", (np.percentile(t[:, 0], 95) - b0[0]).round(1), "beats", (t[:, 0] < z[0]).mean(), (t[:, 1] < z[1]).mean())
r = pool("rescue_new", "flag"); r.rename("ret").rename_axis("date").round(8).to_csv(W / "returns_three_books_flag_rebuilt.csv"); print("rebuilt, refilled nightly", st(r), ((1 + r).groupby(r.index.year).prod() * 100 - 100).round(1).to_dict(), "base", ((1 + pool("rescue_new", "base")).groupby(r.index.year).prod() * 100 - 100).round(1).to_dict())
