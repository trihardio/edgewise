"""Attempts to break it. Additive daily P&L per $ of current equity, so any weight pattern is a dot product."""
from book import *
import itertools
f = H / "data/U.pkl"
def build(T, price="cr_pre", cm=1.0, extra=0.0):
    P = paths(T, price, cm, extra); U = {}
    for (c, k), g in T.groupby(["c", "k"]):
        A = np.zeros((len(DAYS), 12), np.float32); ok = np.zeros(len(DAYS), bool); n = np.zeros(len(DAYS), int)
        for j in g.index: i = NIX[T.day.iloc[j]]; a, x = P[j]; A[i, a - i:a - i + len(x)] = x; ok[i] = True; n[i] = T.n.iloc[j]
        U[c, k] = (A, ok, n)
    return U
def curve(U, wc, ks="all", fri=False):
    """wc: {coin: weight per entry day 0..1}"""
    o = np.zeros(len(DAYS) + 12)
    for c in wc:
        for k in SETS[ks]:
            A, ok, n = U[c, k]; w = wc[c] * (n == 7 if fri else 1) * (1 if fri else 1 / 7) / 2 / len(SETS[ks]); B = A * w[:, None]
            for q in range(12): o[q:q + len(DAYS)] += B[:, q]
    return pd.Series(o[:len(DAYS)], DAYS)
KEY = {"ramp.25-.75": lambda p: np.clip(2 * (p - .25), 0, 1), "ramp.4-.9": lambda p: np.clip(2 * (p - .4), 0, 1), ">=.5": lambda p: (p >= .5) * 1., ">=.6": lambda p: (p >= .6) * 1.}
def keys(st, dv, key=">=.6", lag=1, how="both"):
    s = np.nan_to_num(KEY[key](st.shift(lag).reindex(DAYS).fillna(0).values)); o = {}
    for c in ("BTC", "ETH"): d = np.nan_to_num(KEY[key](dv[c].reindex(DAYS).fillna(0).values)); o[c] = {"both": np.minimum(s, d), "dvol": d, "state": s, "always": np.ones(len(DAYS))}[how]
    return o
sr = lambda r: r.mean() / r.std() * 365 ** .5 if r.std() > 0 else 0.
MENU = list(itertools.product(SETS, KEY, (False, True)))
def chain(U, st, dv, lag=1, how="both", picks=None, U2=None):
    V = {v: curve(U, keys(st, dv, v[1], lag, "both"), v[0], v[2]) for v in MENU} if picks is None else None; pk = picks or {}
    if picks is None:
        for y in range(2021, 2027): z = {v: sr(V[v][:f"{y-1}-12-29"]) for v in V}; pk[y] = max(z, key=z.get)
    W = {v: curve(U2 or U, keys(st, dv, v[1], lag, how), v[0], v[2]) for v in set(pk.values())}
    return pd.concat([W[pk[y]][str(y)] for y in range(2021, 2027)]), pk
def show(nm, r, y0="2021"): s = stat(r, y0); print(f"{nm:46} yr {s['cagr']:6.2f} sr {s['sh']:5.2f} dd {s['dd']:5.1f} | " + " ".join(f"{y%100}:{v:+.1f}" for y, v in s["yr"].items()), flush=True)
def episodes(r): on = (r != 0).astype(int); g = (on.diff() == 1).cumsum(); return r[on == 1].groupby(g[on == 1]).sum()

if __name__ == "__main__":
    T = load(); st = load_state(); dv = {c: dvol_rank(c) for c in ("BTC", "ETH")}
    if f.exists(): Us = pickle.load(open(f, "rb"))
    else:
        Us = {}
        for nm, a in {"pre": {}, "post": dict(price="cr_post"), "2x": dict(cm=2), "hit": dict(price="hit"), "hit+half": dict(price="hit", extra=.5)}.items():
            q = T[T[a.get("price", "cr_pre")].notna() & ((T.live) | T.hit.notna() if "hit" in nm else True)].reset_index(drop=True); Us[nm] = build(q, **a)
        pickle.dump(Us, open(f, "wb"))
    U = Us["pre"]; r, pk = chain(U, st, dv); print("my picks", {y: " ".join(map(str, v)) for y, v in pk.items()})
    show("my rolling choice", r); base = pk
    lab = {y: ("PS" if y == 2021 else "all", ">=.6", False) for y in range(2021, 2027)}; L, _ = chain(U, st, dv, picks=lab); show("the lab's picks on my build", L); L.rename("ret").rename_axis("date").to_csv(H / "data/mine_final.csv")
    for nm in ("post", "2x", "hit", "hit+half"): show(f"lab picks, {nm}", chain(U, st, dv, picks=lab, U2=Us[nm])[0]); 
    show("my choice, 2x", chain(U, st, dv, picks=base, U2=Us["2x"])[0])
    for h in ("dvol", "state", "always"): show(f"lab picks, {h} key only", chain(U, st, dv, picks=lab, how=h)[0])
    al = {y: ("all", ">=.6", False) for y in range(2021, 2027)}; A, _ = chain(U, st, dv, picks=al); show("all three at .6 every year (no choice)", A)
    dv2 = {c: dvol_rank(c, "2021-03-24") for c in ("BTC", "ETH")}; show("true DVOL only, no proxy before 24 Mar 2021", chain(U, st, dv2, picks=lab)[0])
    for lag in (2, 3, 6, 11): show(f"state {lag-1} days later", chain(U, st, dv, lag=lag, picks=lab)[0])
    for k in ("IB", "IC", "PS"): show(f"{k} only", chain(U, st, dv, picks={y: (k, ">=.6", False) for y in range(2021, 2027)})[0])
    for c in ("BTC", "ETH"): w = keys(st, dv); show(f"{c} alone, full size", 2 * curve(U, {c: w[c]})["2021":])
    show("Fridays only", curve(U, keys(st, dv), "all", True)["2021":])
    for n in range(4, 11): w = {c: v * (U[c, "IB"][2] == n) for c, v in keys(st, dv).items()}; x = 7 * curve(U, w)["2021":]; print(f"   entry {n} days out: yr {stat(x)['cagr']} sr {stat(x)['sh']}")
    pre = curve(U, keys(st, dv, "ramp.25-.75"), "all", True); show("fresh: Friday, soft keys, 2019H2-2020", pre["2019-07":"2020-12"], "2019")
    show("fresh: Friday, .6 keys", curve(U, keys(st, dv), "all", True)["2019-07":"2020-12"], "2019"); show("fresh: Friday soft, DVOL proxy only", curve(U, keys(st, dv, "ramp.25-.75", how="dvol"), "all", True)["2019-07":"2020-12"], "2019"); show("fresh: daily .6", curve(U, keys(st, dv))["2019-07":"2020-12"], "2019")
    for nm, x in (("lab picks", L), ("my choice", r)):
        e = episodes(x); wk = (x + 1).resample("W-FRI").prod() - 1; w = wk[wk != 0]; b = e.sort_values(ascending=False)
        print(f"{nm}: days open {100*(x != 0).mean():.0f}%, episodes {len(e)}, won {(e > 0).sum()}, best 1/2/3 episodes make {100*b.iloc[:1].sum()/x.sum():.0f}/{100*b.iloc[:2].sum()/x.sum():.0f}/{100*b.iloc[:3].sum()/x.sum():.0f}% of the total; t on episodes {e.mean()/e.std()*len(e)**.5:.2f}; weeks {len(w)} t {w.mean()/w.std()*len(w)**.5:.2f}; worst day {100*x.min():.2f}% ({x.idxmin().date()}), worst 7d {100*x.rolling(7).sum().min():.2f}%")
        for y in (2025, 2022): z = x[x.index.year != y]; print(f"   without {y}: {100*((1+z).prod()**(365/len(z))-1):.2f}% a year, sr {sr(z):.2f}")
        rng = np.random.default_rng(1); v = x.values; n = len(v); o = []
        for _ in range(3000): i = (rng.integers(0, n, n // 60 + 1)[:, None] + np.arange(60)).ravel()[:n] % n; o.append(100 * (np.prod(1 + v[i]) ** (365 / n) - 1))
        print(f"   resampled 60-day blocks: 5% {np.quantile(o, .05):.1f} median {np.median(o):.1f} 95% {np.quantile(o, .95):.1f}, share below zero {np.mean(np.array(o) < 0):.3f}")
        for k in (2, 3): s = stat(k * x); print(f"   size {k}x: {s['cagr']}% dd {s['dd']}")
    # luck: slide the state in time, both keys kept in their own rhythm
    ix = np.arange(len(DAYS)); s0 = st.shift(1).reindex(DAYS).fillna(0).values; d0 = {c: dv[c].reindex(DAYS).fillna(0).values for c in dv}; m21 = DAYS >= "2021-01-01"
    def sl(kst, kdv): s = np.roll(s0, kst); return curve(U, {c: ((np.minimum(s, np.roll(d0[c], kdv))) >= .6) * 1. for c in d0})[m21]
    real = sl(0, 0); rs = [sl(k, 0) for k in range(45, len(DAYS) - 45, 7)]; z = np.array([sr(x) for x in rs]); cg = np.array([stat(x)["cagr"] for x in rs]); print(f"slide the state only: real sr {sr(real):.2f} yr {stat(real)['cagr']}; {len(z)} slides median sr {np.median(z):.2f} 95% {np.quantile(z, .95):.2f} max {z.max():.2f}, as good {np.mean(z >= sr(real)):.3f}; yr median {np.median(cg):.1f} as good {np.mean(cg >= stat(real)['cagr']):.3f}")
    rs = [sl(k, k) for k in range(45, len(DAYS) - 45, 7)]; z = np.array([sr(x) for x in rs]); cg = np.array([stat(x)["cagr"] for x in rs]); print(f"slide both keys together: median sr {np.median(z):.2f} 95% {np.quantile(z, .95):.2f}, as good {np.mean(z >= sr(real)):.3f}; yr median {np.median(cg):.1f} 95% {np.quantile(cg, .95):.1f}")
    pb = pd.read_parquet(D / "perp_BTC.parquet").perp; pb = pb[pb.index.hour == 8]; pb.index = pb.index.normalize(); b = pb.pct_change().reindex(L.index).fillna(0); on = L != 0; print("beta to bitcoin", round(np.polyfit(b, L, 1)[0], 4), "on open days", round(np.polyfit(b[on], L[on], 1)[0], 4))
    X = T[(T.day >= "2021-01-01") & (T.n == 7) & ~T.live].copy(); X["s"] = st.shift(1).reindex(X.day).values; X["v"] = np.where(X.c == "BTC", dv["BTC"].reindex(X.day), dv["ETH"].reindex(X.day)); X = X[(X.s >= .6) & (X.v >= .6)]; X["net"] = X.cr_pre + X.pay - X.sp - X.fee - X.dv; X["risk"] = X.wid - X.cr_pre + X.sp + X.fee
    print("Friday trades 2021+:", len(X), "Fridays", X.day.nunique(), "win", round((X.net > 0).mean(), 3), "avg R", round((X.net / X.risk).mean(), 3), "credit bp", (X.groupby("k").cr_pre.mean() * 1e4).round(0).to_dict(), "net bp", (X.groupby("k").net.mean() * 1e4).round(0).to_dict(), "risk bp", (X.groupby("k").risk.mean() * 1e4).round(0).to_dict())
