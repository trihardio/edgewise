"""Claim 2, own rebuild: Recovery Leaders as written and all 128 versions in one account. Own signals, voters, account. Prices: repaired table (round 22). -> data/rec.parquet, returns_recovery_all_rebuilt.csv"""
import sys, itertools, pathlib, warnings; sys.dont_write_bytecode = True; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
W = pathlib.Path(__file__).resolve().parent; RR = W.parents[1]; z = np.load(RR / "round22/idx_dead/data/mirror/new/scripts/research/round20/review_idx_improve/data/panel.npz")
d = pd.DatetimeIndex(z["days"]); a0 = d.searchsorted(pd.Timestamp("2010-01-01")); names = [str(x) for x in z["names"]]; O, H, L, C0, R0, val, vw = (z[k][a0:].astype("float64") for k in ("O", "H", "L", "C", "R", "val", "vw")); X = pd.Series(z["X"])
dl = lambda x, k=1: np.vstack([x[:k] * np.nan, x[:-k]]); fr = pd.DataFrame
lab = np.where((X > X.rolling(200).mean()) & (X.rolling(50).mean() > X.rolling(200).mean()), 1, np.where((X < X.rolling(200).mean()) & (X.rolling(50).mean() < X.rolling(200).mean()), -1, 0))[a0:]; d = d[a0:]; T, N = C0.shape
tr = (val > 0) & np.isfinite(C0); C = fr(np.where(tr, C0, np.nan)).ffill(limit=60).to_numpy(); Rw = fr(np.where(tr, R0, np.nan)).ffill(limit=60).to_numpy(); fac = C / Rw
s50 = fr(C).rolling(50, min_periods=50).mean().to_numpy(); s100 = fr(C).rolling(100, min_periods=100).mean().to_numpy(); hi = {h: dl(fr(C).rolling(h, min_periods=int(.8 * h)).max().to_numpy()) for h in (120, 250)}
pc = dl(C); TR = np.fmax(H - L, np.fmax(abs(H - pc), abs(L - pc))); a14 = fr(TR).rolling(14, min_periods=7).mean().to_numpy(); a22 = fr(TR).rolling(22, min_periods=11).mean().to_numpy(); h22 = fr(H).rolling(22, min_periods=11).max().to_numpy()
v20 = fr(np.where(tr, val, 0)).rolling(20, min_periods=20).mean().to_numpy(); pool = (v20 >= 1e9) & (Rw >= 60) & (fr(tr.astype(float)).rolling(20, min_periods=20).mean().to_numpy() >= .9 - 1e-9) & tr
r1 = fr(C).pct_change(fill_method=None); sm = (C / dl(C, 252) - 1) / r1.rolling(250, min_periods=200).std().to_numpy(); smp = fr(np.where(pool, sm, np.nan)).rank(axis=1, pct=True).to_numpy()
ok = (pool if "poolbreadth" in sys.argv else tr) & np.isfinite(s50); br = (ok & (C > s50)).sum(1) / np.maximum(ok.sum(1), 1); weak = {"ihsg": lab < 0, "br": br < .3}; fine = {"ihsg": lab >= 0, "br": br > .5}
tick = lambda p: np.select([p < 200, p < 500, p < 2000, p < 5000], [1., 2., 5., 10.], 25.); rt = pd.read_csv(RR / "round19/idx52w/data/IRSTCI01IDM156N.csv", index_col=0, parse_dates=True).iloc[:, 0]; rt = pd.to_numeric(rt, errors="coerce").dropna(); rt = rt.reindex(rt.index.union(d)).ffill().bfill().reindex(d).to_numpy() / 100 * .8
GAP = np.r_[0, np.diff(d.values).astype("timedelta64[D]").astype(int)] / 365; VER = list(itertools.product((20, 40, 60, 90), (120, 250), ("ihsg", "br"), (5, 10), ("A", "B"), (0., .7)))


def voter(v, rng=None):
    w, h, k, K, ex, q = v; on = (pd.Series(weak[k]).rolling(w, min_periods=1).max().to_numpy() > 0) & fine[k]; out = np.zeros((T, N), "float32"); held = {}; ep = []
    for t in range(260, T):
        for j in list(held):
            e, stop, t0 = held[j]; c = C[t, j]
            if not c > 0: del held[j]; continue
            if ex == "B": stop = max(stop, h22[t, j] - 3 * a22[t, j])
            if c < (s50 if ex == "A" else s100)[t, j] or c <= stop or (ex == "A" and t - t0 >= 60): del held[j]
            else: held[j] = (e, stop, t0)
        if on[t] and len(held) < K:
            j = np.flatnonzero(pool[t] & (C[t] > hi[h][t]) & (C[t] > s50[t]) & (np.nan_to_num(smp[t]) >= q)); j = j[np.argsort(-np.nan_to_num(smp[t, j]), kind="stable")]
            for i in j:
                if len(held) >= K: break
                if i not in held: held[i] = (C[t, i], C[t, i] - 3 * a14[t, i], t)
        for j in held: out[t, j] = 1. / K
    return out


def deal(wv, rng):
    """the same wishes (day in, day out, size) given to random stocks of that day's pool"""
    out = np.zeros_like(wv); on = wv > 0
    for j in np.flatnonzero(on.any(0)):
        e = np.flatnonzero(np.diff(np.r_[0, on[:, j].astype(int), 0]))
        for a, b in zip(e[::2], e[1::2]): out[a:b, rng.choice(np.flatnonzero(pool[a]))] += wv[a, j]
    return out


def account(w, avg=True, cm=1., cash0=1e8, band=.005, hold=False, a="2012-10-01", delay=0, sellonly=False, bills=True, cap=.10):
    t0 = d.searchsorted(pd.Timestamp(a)); P = O.copy()
    if avg: m = np.isin(d.year, range(2020, 2025)); P[m] = np.where(vw[m] > 0, vw[m], P[m])
    P = np.where(P > 0, P, C); cash, sh, eq, inv, tov, bk = cash0, np.zeros(N), np.full(T, cash0, float), np.zeros(T), 0., np.zeros(N); last = np.zeros(N, int); w = np.minimum(w, cap); Ew = cash0
    cf = fr(C0).ffill().to_numpy()
    for t in range(t0, T):
        cash *= 1 + (rt[t] * GAP[t] if bills else 0); E = eq[t - 1]; g = w[t - 1 - delay]; cur = np.nan_to_num(sh * cf[t - 1]); last = np.where(tr[t], t, last); f = np.where(np.isfinite(fac[t]), fac[t], 1.); rp = P[t] / f; tk = tick(np.nan_to_num(rp)) * cm
        one = H[t] == L[t]; up, dn = one & (C[t] > 1.05 * C[t - 1]), one & (C[t] < .935 * C[t - 1]); dv = g * E - cur
        go = np.where(g == 0, sh > 0, abs(dv) > band * E) if not hold else ((g == 0) & (sh > 0)) | ((g > 0) & (sh == 0))
        for j in np.flatnonzero(go & (dv < 0) & tr[t] & ~dn & (P[t] > 0)):
            n = sh[j] if g[j] == 0 else min(sh[j], np.floor(-dv[j] / cf[t - 1, j] / f[j] ** -1 / 100) * 100 / f[j] if False else -dv[j] / cf[t - 1, j]); x = n * (rp[j] - tk[j]) * f[j] * (1 - .0025 * cm); cash += x; tov += x; sh[j] -= n
        for j in np.flatnonzero(go & (dv > 0) & tr[t] & ~up & (P[t] > 0)):
            px = rp[j] + tk[j]; q = np.floor(min(dv[j], cash / (1 + .0015 * cm)) / (px * 100)) * 100
            if q <= 0: continue
            cash -= q * px * (1 + .0015 * cm); sh[j] += q / f[j]
        for j in np.flatnonzero((sh > 0) & (t - last > 60)): cash += .1 * sh[j] * cf[t, j]; sh[j] = 0
        v = np.nansum(sh * cf[t]); eq[t] = cash + v; inv[t] = v / eq[t]
    e = pd.Series(eq, d); r = e.pct_change().fillna(0); r.attrs = dict(inv=float(inv[d >= "2013"].mean()), tov=tov); return r


def st(r): e = (1 + r).cumprod(); return 100 * (e.iloc[-1] ** (242 / len(r)) - 1), r.mean() / r.std() * 242 ** .5, -100 * (e / np.maximum(e.cummax(), 1) - 1).min()
bil = pd.Series(rt * GAP, d)["2013":]
def show(n, r, q=None):
    i = r.attrs.get("inv", 0); r = r["2013":"2026-12-21"]; s = st(r); x = r - bil.reindex(r.index); tt = ""
    if q is not None: q = q["2013":"2026-12-21"]; u = r - bil.reindex(r.index); y = q - bil.reindex(r.index); dd = u / u.std() - y / y.std(); tt = f" t {dd.mean() / dd.std() * len(dd) ** .5:+.1f}"
    print(f"{n:34s} {s[0]:5.1f} Sh {s[1]:.2f} ({x.mean() / x.std() * 242 ** .5:.2f}) fall {s[2]:.1f}{tt} inv {i:.2f} |", " ".join(f"{100 * v:.0f}" for v in (1 + r).groupby(r.index.year).prod() - 1), flush=True)


if __name__ == "__main__":
    b = d >= "2013"; print("days", d[0].date(), d[-1].date(), "pool by year", {int(y): int(pool[d.year == y].sum(1).mean()) for y in range(2013, 2027, 2)}, "weak share", {k: round(float(v[b].mean()), 2) for k, v in weak.items()})
    M = {v: voter(v) for v in VER}; w0 = M[(40, 250, "ihsg", 10, "A", 0.)]; wm = sum(M.values()) / len(VER); w5 = M[(40, 250, "ihsg", 5, "A", 0.)]; np.save(W / "data/rec_w.npy", wm.astype("float32")); R = {}
    print("entry days of the rule as written", int(((w0 > 0) & ~(np.vstack([w0[:1] * 0, w0[:-1]]) > 0))[b].any(1).sum()), "trades", int(((w0 > 0) & ~(np.vstack([w0[:1] * 0, w0[:-1]]) > 0))[b].sum()))
    R["old"] = account(w0, hold=True, cap=1.); show("as written, held", R["old"]); R["old band"] = account(w0, cap=1.); show("as written, topped up", R["old band"]); R["old5"] = account(w5, hold=True, cap=1.); show("as written, five slots", R["old5"])
    R["all"] = account(wm); show("all 128", R["all"], R["old"]); show("   t against topped up", R["all"], R["old band"])
    for n, k in (("table open", dict(avg=False)), ("2x costs", dict(cm=2.)), ("one session late", dict(delay=1)), ("Rp 1 bn", dict(cash0=1e9)), ("no interest", dict(bills=False)), ("no band", dict(band=0.)), ("band 1%", dict(band=.01))):
        q = {**k}; R["all " + n] = account(wm, **q); show("all 128, " + n, R["all " + n])
        if n in ("2x costs", "table open", "one session late"): R["old " + n] = account(w0, hold=True, cap=1., **q); show("  as written, " + n, R["old " + n])
    S = np.array([st(account(v, hold=True, cap=1.)["2013":]) for v in M.values()]); print("single versions: median", np.median(S, 0).round(2), "share with Sharpe over the rule as written", (S[:, 1] > st(R["old"]["2013":])[1]).mean().round(2))
    rng = np.random.default_rng(7); Q = np.array([st(account(sum(deal(M[v], rng) for v in VER) / len(VER))["2013":]) for _ in range(12)]); print("dealt to random stocks: mean", Q.mean(0).round(2), "best", Q[:, 0].max().round(1), Q[:, 1].max().round(2)); pd.DataFrame(R).to_parquet(W / "data/rec.parquet")
    R["all"]["2013":"2026-12-21"].rename("ret").rename_axis("date").round(8).to_csv(W / "returns_recovery_all_rebuilt.csv")
