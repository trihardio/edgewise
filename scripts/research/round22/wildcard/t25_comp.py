"""Who holds it, who is selling it short, who failed to deliver: one score of price-free facts, refitted each January on earlier years only (ridge on ranks). Every second Wednesday, bought one full session later."""
from us import *
sv = pd.read_parquet(D / "sv.parquet"); sv["r"] = (sv.sv / sv.tv).astype("f4"); sv = sv[sv.tv > 5000]; ds = np.array(sorted(sv.s.unique())); tix = np.searchsorted(days, ds.astype("datetime64[D]")) + 1
def fill(j, v): a = np.full(N, np.nan, "f4"); a[np.asarray(j)] = np.asarray(v, "f4"); return a
SV = {t: fill(x.j, x.r) for t, (s, x) in zip(tix, sv.groupby("s"))}; ts = [t for t in sorted(SV) if 300 < t < T - 1]
q = pd.read_parquet(D / "ftd_half.parquet"); q["t"] = np.searchsorted(days, q.known.values.astype("datetime64[D]")); FT = {t: fill(x.j, x.q) for t, x in q.groupby("t")}; fk = np.array(sorted(FT))
f = pd.read_parquet(D / "f13_q.parquet"); f["t"] = np.searchsorted(days, (f.q + pd.Timedelta(days=51)).values.astype("datetime64[D]")); F3 = {t: (fill(x.j, (x.ni - x.nd) / x.n), fill(x.j, (x.n_new - x.n_exits) / x.n), fill(x.j, x.dsh)) for t, x in f[f.n >= 5].groupby("t")}; f3 = np.array(sorted(F3))
s = pd.read_parquet(D / "si.parquet"); s["t"] = np.searchsorted(days, s.s.values.astype("datetime64[D]")) + 10; SI = {t: (fill(x.j, x.si), fill(x.j, x.si / x.adv.clip(lower=1))) for t, x in s.groupby("t")}; sk = np.array(sorted(SI))
NAMES = ["sv", "sv4", "sv_own", "fails/vol", "fails/shares", "13F adders", "13F new", "13F bought", "13F age", "short/shares", "days to cover"]
def last(k, t): i = np.searchsorted(k, t, "right") - 1; return k[i] if i >= 0 else None
rk = lambda a: (pd.Series(a).rank(pct=True) - .5).fillna(0).values.astype("f4"); rows = []
for n, t in enumerate(ts):
    if n % 2 or n < 26: continue
    m = np.flatnonzero(ok(t, mc=(5e7, 1e13), dv=5e5, px=2)); p = [SV[u][m] for u in ts[n - 26:n]]
    with np.errstate(all="ignore"), __import__("warnings").catch_warnings():
        __import__("warnings").simplefilter("ignore"); sh = (np.array(MC[t - 1]) / np.array(P[t - 1]))[m]; vol = (np.array(DV20[t - 1]) / np.array(P[t - 1]))[m]; now = SV[t][m]; x = [now, np.nanmean([*p[-3:], now], 0), (now - np.nanmean(p, 0)) / np.nanstd(p, 0)]
        a = last(fk, t); ft = np.nan_to_num(FT[a][m]) if a is not None and t - a < 30 else np.full(len(m), np.nan); x += [ft / vol, ft / sh]
        a = last(f3, t); x += [F3[a][0][m], F3[a][1][m], F3[a][2][m] / sh, np.full(len(m), 0.)] if a is not None and t - a < 70 else [np.full(len(m), np.nan)] * 3 + [np.full(len(m), 0.)]
        age = (t - a) / 63 if a is not None and t - a < 70 else 1.; b = last(sk, t); x += [SI[b][0][m] / sh, SI[b][1][m]] if b is not None and t - b < 30 else [np.full(len(m), np.nan)] * 2
    mc = np.array(MC[t - 1])[m]; sz = np.digitize(mc, (3e8, 2e9)); Z = np.zeros((len(m), 14), "f4")
    for g in range(3):
        k = sz == g
        for c in range(11): Z[k, c] = rk(x[c][k]) if c != 8 else 0
    Z[:, 11] = Z[:, 5] * (age < .35); Z[:, 12] = Z[:, 3] * (sz == 0); Z[:, 13] = Z[:, 0] * (sz == 2); y = np.clip(fwd(t, 10)[m], -.5, .5) if t + 10 < T else np.full(len(m), np.nan)
    for g in range(3): k = sz == g; y[k] -= np.nanmean(y[k])
    rows.append((t, m, sz, Z, y.astype("f4"), np.array(DV20[t - 1])[m]))
print("dates", len(rows), days[rows[0][0]], days[rows[-1][0]], "names a date", int(np.mean([len(r[1]) for r in rows])), flush=True)
Y = pd.to_datetime([days[r[0]] for r in rows]).year.values; res = []
for yr_ in range(2013, 2027):
    tr = [r for r, y in zip(rows, Y) if y < yr_ and r[0] + 12 < np.searchsorted(days, np.datetime64(f"{yr_}-01-01"))]; A = np.zeros((14, 14)); b = np.zeros(14)
    for r in tr: g = np.isfinite(r[4]); A += r[3][g].T @ r[3][g] / g.sum(); b += r[3][g].T @ r[4][g] / g.sum()
    w = np.linalg.solve(A / len(tr) + .02 * np.eye(14), b / len(tr))
    for r, y in zip(rows, Y):
        if y != yr_: continue
        sc = r[3] @ w; row = [days[r[0]], y]
        for g in range(3):
            k = (r[2] == g) & np.isfinite(r[4]); 
            if k.sum() < 50: row += [np.nan] * 3; continue
            u = pd.Series(sc[k]).rank(pct=True).values; row += [r[4][k][u > .95].mean(), r[4][k][u <= .05].mean(), pd.Series(sc[k]).corr(pd.Series(r[4][k]), method="spearman")]
        res.append(row)
    if yr_ in (2014, 2020, 2026): print(yr_, "weights bp", dict(zip(NAMES + ["adders fresh", "fails small", "sv large"], (w * 1e4).round(0).astype(int))), flush=True)
e = pd.DataFrame(res, columns=["d", "y"] + [f"{a}{g}" for g in ("50-300m", "300m-2bn", "2bn+") for a in ("top ", "bottom ", "corr ")]); e.to_parquet(D / "t25.parquet")
for g in ("50-300m", "300m-2bn", "2bn+"):
    a, b, c = e["top " + g], e["bottom " + g], e["corr " + g]; print(f"{g}: next 10 sessions, best 5% {a.mean()*1e4:+.0f}bp t {tst(a):.1f}, worst 5% {b.mean()*1e4:+.0f}bp t {tst(b):.1f}, rank corr {c.mean():.3f} t {tst(c):.1f} | best by year", (a.groupby(e.y).mean() * 1e4).round(0).astype(int).to_dict())
