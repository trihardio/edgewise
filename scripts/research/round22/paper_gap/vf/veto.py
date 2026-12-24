"""Venue Fade: skip or leave shorts that pay extreme funding.  Same events, legs, 128 versions and yearly choice as the reviewer's venue.py."""
import sys, json, time, pickle
from venue import *
import venue as V
rng = np.random.default_rng(22)
M={'IP':'2025-08-08','OMNI':'2025-07-29','RVN':'2025-06-05','SOPH':'2025-05-28','OM':'2025-05-21','BONK':'2024-11-20','DRIFT':'2024-11-08','UXLINK':'2024-09-03','GAL':'2024-07-11','STG':'2024-05-30','BLUR':'2023-06-27'}
def all_events():
    E = events(); add = []
    for c, d in M.items():
        for s in B2S.get(c, []):
            i = T0.searchsorted(pd.Timestamp(d) + pd.Timedelta(days=2)); j = J[s]
            if not np.isfinite(op[i, j]) or i - first[j] < 504 or np.nansum(np.asarray(qv[i-72:i, j])) < 3e6: continue
            add.append((i, "U", s, j, float(cl[i-1, j] / op[i-72, j] - 1), np.nansum(np.asarray(qv[i-72:i, j]))))
    F = pd.concat([E, pd.DataFrame(add, columns=E.columns)]).sort_values(["i", "qv"], ascending=[True, False]).reset_index(drop=True)
    F["f24"] = [float(np.nansum(fu[i-23:i+1, j])) for i, j in zip(F.i, F.j)]           # paid by shorts when negative; the 00:00 stamp is known at the fill
    F["f8"] = [3 * float(np.nansum(fu[i-7:i+1, j])) for i, j in zip(F.i, F.j)]
    return F
LEG = {}
def leg2(e, H, hed, stop, fx, mult=1.0):
    k0 = (int(e.i), int(e.j), H, hed, stop, fx, mult)
    if k0 in LEG: return LEG[k0]
    c1, c2 = .0015 * mult, .001 * mult
    i, j = int(e.i), int(e.j); x = min(i + H * 24, N - 1); o = pd.Series(np.asarray(op[i:x+1, j], float)).ffill().to_numpy(); p0 = o[0]; h = np.asarray(hi[i:x, j], float); n = len(o) - 1
    raw = np.asarray(fu[i+1:x+1, j], float); f = np.concatenate([[0], np.cumsum(raw * o[1:] / p0)]); v = 1 - o / p0 + f
    hit = np.where(h >= 1.3 * p0)[0] if stop else []
    end = hit[0] + 1 if len(hit) else n
    out = None
    if fx is not None:                                     # looked at every full hour; closed at the open of the next one
        c = np.concatenate([[0], np.cumsum(raw)]); past = np.asarray(fu[max(i-23, 0):i+1, j], float)
        for k in range(1, n):
            day = c[k] - c[max(k-24, 0)] + (past[k:].sum() if k < 24 else 0)
            if day < -fx: out = k + 1; break
    if out is not None and out < end: n = out; v = v[:n+1].copy()
    elif len(hit): k = hit[0] + 1; px = max(1.3 * p0, o[hit[0]]) * 1.01; v = v[:k+1].copy(); v[k] = 1 - px / p0 + f[k]; n = k
    else: v = v.copy()
    v = v - c1; v[-1] -= c1 * (1 - v[-1])
    if hed:
        g = hedge(i, n)
        if g is None: LEG[k0] = None; return None
        g = np.pad(g[:n+1], (0, n + 1 - len(g[:n+1])), "edge"); v = v + (g - 1) - c2 - .0003 * np.arange(n + 1) / 24; v[-1] -= c2
    LEG[k0] = v; return v
def book2(E, H, hed, stop, jump, vens, fx=None, mult=1.0, size=.1):
    e = E[E.ven.isin(list(vens))]; e = e[e.jump > .1] if jump else e
    days = np.arange(0, N, 24); pos = []; eq = 1.; out = np.zeros(len(days)); tr = []
    byday = {}
    for r in e.itertuples(): byday.setdefault(r.i // 24, []).append(r)
    for d in range(len(days) - 1):
        a = days[d]; pnl = 0
        for r in byday.get(d, []):
            i = r.i
            if any(p[0] == r.sym for p in pos) or len(pos) >= 10: continue
            v = leg2(r, H, hed, stop, fx, mult)
            if v is None: continue
            pos.append((r.sym, i, size * eq, v)); tr.append((T0[i], r.ven, r.sym, v[-1], len(v) - 1, r.f24, r.f8))
        keep = []
        for s, i, z, v in pos:
            k0, k1 = max(a - i, 0), a + 24 - i; p0 = v[min(k0, len(v)-1)] if a > i else 0; pnl += z * (v[min(k1, len(v)-1)] - p0)
            if k1 < len(v) - 1: keep.append((s, i, z, v))
        pos = keep; out[d] = pnl / eq; eq += pnl
    return pd.Series(out, index=T0[days]), pd.DataFrame(tr, columns="t ven sym ret hrs f24 f8".split())
def chain(E, fx=None, mult=1.0):
    R = {g: book2(E, g[1], g[2], g[3], g[4], g[0], fx, mult) for g in GRID}; ch, pk = [], {}
    for y in range(2022, 2027):
        s = {g: (x[0][:str(y-1)].mean() / x[0][:str(y-1)].std() if x[0][:str(y-1)].std() > 0 else -9) for g, x in R.items()}; g = max(s, key=s.get)
        ch.append(R[g][0][str(y)]); pk[y] = g
    return pd.concat(ch), pk, R
def cut(E, how, x):
    return E if x is None else E[E[how] > -x]
if __name__ == "__main__":
    t0 = time.time(); F = all_events(); print("events", len(F), "by year", F.groupby(T0[F.i].year).size().to_dict())
    print("share of events with funding under -x a day (24 h):", {x: round(float((F.f24 < -x).mean()), 3) for x in (.003, .005, .01, .02, .05)})
    base, pk, R0 = chain(F); print("BASE", st(base), yr(base), pk, round(time.time() - t0), flush=True)
    base.rename("ret").rename_axis("date").to_csv(D / "base.csv")
    live = ("UBC", 14, True, True, False); b0, tr = R0[live]; tr = tr[tr.t >= "2022"]
    tr["b"] = pd.cut(tr.f24, [-9, -.02, -.01, -.005, -.002, 0, 9]); print(tr.groupby("b", observed=False).ret.agg(["size", "mean", "median", "min"]).round(3).to_string())
    print("live version", st(b0["2022":]), yr(b0["2022":]))
    res = {}
    for how in ("f24", "f8"):
        for x in (.003, .005, .01, .02, .03, .05):
            c, p, R = chain(cut(F, how, x)); q = R[live][0]["2022":]; res[how, x] = (c, R)
            print("skip", how, x, "chain", st(c), yr(c), "| live version", st(q), flush=True)
    for x in (.005, .01, .02, .03, .05):
        c, p, R = chain(F, fx=x); q = R[live][0]["2022":]; res["exit", x] = (c, R); print("leave", x, "chain", st(c), yr(c), "| live version", st(q), flush=True)
    for a, b in ((.01, .02), (.02, .03), (.02, .05)):
        c, p, R = chain(cut(F, "f24", a), fx=b); res["both", (a, b)] = (c, R); print("skip+leave", a, b, "chain", st(c), yr(c), "| live version", st(R[live][0]["2022":]), flush=True)
    # the procedure: every January the variant (none included) with the best past Sharpe, each on its own yearly version chain and grid
    allR = {("none", 0): R0} | {k: v[1] for k, v in res.items()}; ch = []; pick = {}
    for y in range(2022, 2027):
        s = {(k, g): (r[g][0][:str(y-1)].mean() / r[g][0][:str(y-1)].std() if r[g][0][:str(y-1)].std() > 0 else -9) for k, r in allR.items() for g in GRID}
        (k, g) = max(s, key=s.get); pick[y] = (k, g); ch.append(allR[k][g][0][str(y)])
    c = pd.concat(ch); print("ROLLING choice of variant and version", st(c), yr(c), pick); c.rename("ret").rename_axis("date").to_csv(D / "rolling_variant.csv")
    c = sum(v[0] for v in res.values()) / len(res); print("average of all", len(res), "variants", st(c), yr(c)); c.rename("ret").rename_axis("date").to_csv(D / "average_variant.csv")
    pickle.dump({k: v[0] for k, v in res.items()}, open(D / "variants.pkl", "wb"))
    # luck: drop as many random events a year as the 1% rule drops
    n = (F.f24 < -.01).groupby(T0[F.i].year).sum().to_dict(); yrs = T0[F.i].year.to_numpy(); luck = []
    for _ in range(200):
        drop = np.concatenate([rng.choice(np.where(yrs == y)[0], k, replace=False) for y, k in n.items() if k]) if sum(n.values()) else []
        r = book2(F.drop(index=F.index[drop]), 14, True, True, False, "UBC")[0]["2022":]; luck.append((st(r)["cagr"], st(r)["sh"]))
    l = pd.DataFrame(luck, columns=["cagr", "sh"]); mine = st(res["f24", .01][1][live][0]["2022":])
    print("random drops of the same size, live version: cagr", l.cagr.quantile([.05, .5, .95]).tolist(), "mine", mine, "beaten by", round(float((l.sh >= mine["sh"]).mean()), 3), n, round(time.time() - t0))
