"""Inside the fast list (top fifth over 20 sessions, near the year high, market state above .4): which facts separate the names that go on? Weekly, upper less lower third, 5, 10 and 20 sessions from the next open."""
from fs import *; import glob
C, O, H, L, U, tk = (m(k) for k in ("C", "O", "H", "L", "U", "tick")); S = roll_rank(pd.Series(BR).rolling(5).mean()); r20 = lagk(20); p20 = prank(r20); lst = U & (p20 > .8) & (np.asarray(m("hi")) > .9) & (S >= .4)[:, None] & (C > m("ma50"))
PC = np.vstack([C[:1], C[:-1]]); r1 = np.nan_to_num(C / PC - 1); on = np.nan_to_num(O / PC - 1); id_ = r1 - on; roll = lambda x, n, f="sum": getattr(pd.DataFrame(x).rolling(n, min_periods=int(.7 * n)), f)().to_numpy("float32")
v = d_("val"); fq = d_("freq"); v20 = m("v20"); sec = np.load(I20 / "data/np/sec.npy"); sr = np.full((T, N), np.nan, "float32")
for s in np.unique(sec):
    k = sec == s; sr[:, k] = np.nanmean(np.where(U[:, k], r20[:, k], np.nan), axis=1)[:, None]
F_ = {"largest day / 20-day gain": roll(r1, 20, "max") / (np.abs(r20) + .02), "share of up days": roll((r1 > 0).astype("float32"), 20), "gain made overnight": roll(on, 20), "gain made in the session": roll(id_, 20), "volatility 60": m("vol60"), "value 20 / value 120": v20 / roll(np.nan_to_num(v20), 100, "mean"), "value traded": v20, "tick size": tk,
      "20-day gain itself": r20, "last 5 sessions": m("r5"), "gain of 21 to 60 sessions back": (1 + lagk(60)) / (1 + r20) - 1, "yearly strength": m("rsm"), "neural score": m("netsm"), "gain over its sector": r20 - sr, "sector gain": sr, "distance over the 50-day": C / m("ma50") - 1, "value per trade 20/100": roll(np.nan_to_num(v), 20) / roll(np.nan_to_num(fq), 20) / (roll(np.nan_to_num(v), 100) / roll(np.nan_to_num(fq), 100)), "close against day average, 20d": roll(np.nan_to_num(C / d_("VW") - 1), 20, "mean"), "bid less offer value": roll(np.nan_to_num((d_("bv") - d_("ov")) / (d_("bv") + d_("ov"))), 5, "mean")}
nO = np.vstack([O[1:], np.full((1, N), np.nan, "float32")]); fw = {n: np.vstack([C[n:], np.full((n, N), np.nan, "float32")]) / nO - 1 for n in (5, 10, 20)}; A = at("2008-01-01")
print("list size", lst[A:].sum(1)[lst[A:].any(1)].mean().round(1)); w = [t for t in range(A, T - 21, 5) if lst[t].sum() >= 9]; print("weeks", len(w))
for k, f in F_.items():
    o = []
    for n in (5, 10, 20):
        d, y = [], []
        for t in w:
            j = np.where(lst[t] & np.isfinite(f[t]) & np.isfinite(fw[n][t]))[0]
            if len(j) < 9 or np.ptp(f[t, j]) == 0: continue
            q = np.argsort(f[t, j], kind="stable"); c = len(j) // 3; d.append(fw[n][t, j[q[-c:]]].mean() - fw[n][t, j[q[:c]]].mean()); y.append(YR[t])
        d, y = np.array(d), np.array(y); tt = lambda x: x.mean() / x.std() * (len(x) / max(1, n / 5)) ** .5 if len(x) > 5 else np.nan; o.append(f"{100 * d.mean():+.2f} t{tt(d):+.1f} ({100 * d[y < 2017].mean() if (y < 2017).any() else np.nan:+.2f}/{100 * d[y >= 2017].mean():+.2f})")
    print(f"{k:32s} {len(d):4d}w  " + " | ".join(o), flush=True)
log("a2", len(F_), "facts that split the fast list into upper and lower third")
