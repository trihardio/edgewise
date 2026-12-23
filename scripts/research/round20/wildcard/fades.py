"""FINAL event fades. Upgrade fade (short from the upgrade hour) and prize fade (short from a trading prize's start or end), hedged with BTC+ETH, with the 15 most traded alts, or not at all;
equal size or sized by the coin's own 72 hour volatility. Every January the five settings with the best past Sharpe are held in equal parts."""
import sys; from campfade import *; import campfade as CF
z_ = np.load(D / "alt15.npz"); AR, AF = z_["R"], z_["F"]; MULT = [1.]
def trades(e, H, hedge, late=0, stop=None):
    """list of (h, hourly pnl per $1 short, volatility) after fees, slippage, funding and the hedge's costs"""
    out = []
    for i, h in zip(e.i.values, e.h.values):
        o, f, _ = arr(int(i)); h = int(h) + late; z = min(h + H, NH - 1); p = pd.Series(o[h:z + 1]).ffill().values
        if len(p) < 2 or not np.isfinite(p[0]): continue
        c = COST[int(i)] * MULT[0]; g = -(np.diff(p) / p[0]) + np.nan_to_num(f[h:z]) * p[:-1] / p[0]; g[0] -= c; g[-1] -= c * p[-1] / p[0]; q = np.diff(np.log(o[max(0, h - 73):h])); vol = np.nanstd(q) * 24 ** .5 if np.isfinite(q).sum() > 10 else .1
        if stop:
            k = np.flatnonzero(p[1:] / p[0] - 1 > stop)
            if len(k): k = k[0]; g = np.r_[g[:k + 1], np.zeros(len(g) - k - 1)]; g[k] -= c
        if hedge == "majors":
            for b in (BTC, ETH): x = b[0][h:z + 1]; g = g + .5 * (np.diff(x) / x[0] - np.nan_to_num(b[1][h:z]) * x[:-1] / x[0])
            g[0] -= .0007 * MULT[0]; g[-1] -= .0007 * MULT[0]
        if hedge == "alts": g = g + AR[h:z] - AF[h:z]; g[0] -= .0012 * MULT[0]; g[-1] -= .0012 * MULT[0]
        out.append((h, g, vol))
    return out
def bk(L, size, w=.25, cap=1.):
    x = np.zeros(NH); n = np.zeros(NH)
    for h, g, v in L: k = w if size == "eq" else min(w * 1.2, w * .06 / max(v, .02)); x[h:h + len(g)] += k * g; n[h:h + len(g)] += k
    return x * np.minimum(1, cap / np.maximum(n, 1e-9))
HG = ("majors", "alts", "none"); SZ = ("eq", "vol")
GU = list(itertools.product(FL, HS, HG, SZ)); GP = list(itertools.product(FW, FA, HC3, HG, SZ))
def mat(z, kind, w=.25, **kw):
    out, memo = [], {}
    for c in (GU if kind == "up" else GP):
        k = c[:-1]
        if k not in memo: memo[k] = trades(z[FL[c[0]](z)] if kind == "up" else pick(z, c), c[1] if kind == "up" else c[2], c[-2], **kw)
        out.append(toD(bk(memo[k], c[-1], w)))
    return np.array(out)
def per(L, g_year):
    t = np.array([g.sum() for _, g, _ in L]); d = pd.Series(t).groupby([h // 24 for h, _, _ in L]).mean(); return f"net {100*t.mean():+.2f}% (t {d.mean()/d.std()*len(d)**.5:+.1f}, {len(t)} trades, {len(d)} days, win {100*(t>0).mean():.0f}%)"
if __name__ == "__main__":
    up = pd.read_parquet(D / "up_all.parquet"); cp = CF.table(); a0 = np.flatnonzero(YR == 2020)[0] + 150
    for nm, z, kind, G, y0, w in (("UPGRADE, Binance and Bybit notices", up, "up", GU, 2022, .25), ("UPGRADE, Binance notices only", pd.read_parquet(D / "upfade_ev.parquet"), "up", GU, 2022, .25), ("PRIZE", cp, "pr", GP, 2023, .15)):
        print("=====", nm, len(z), "events, versions", len(G)); y2 = YR[YR >= y0]
        for h_ in HG: print(f"  hedge {h_:6s}", " ".join(f"{H}h " + per(trades(z if kind == "up" else z[z.age < 4320], H, h_), 0) for H in (48, 96, 168)))
        A = mat(z, kind, w); print("  share positive", (A[:, a0:].mean(1) > 0).mean().round(2))
        for K in (1, 5, 10, len(G)): r, pk = roll(A, K, y0, a0, G); print(f"  ROLLING top {K:3d}", st(r), yrs(r, y2))
        r, pk = roll(A, 5, y0, a0, G); print("  picks", pk); pd.DataFrame(dict(date=day[YR >= y0].strftime("%Y-%m-%d"), ret=r)).to_csv(Path(__file__).parent / ("returns_upgrade_fade.csv" if nm.startswith("UPGRADE, Bin") and "and" in nm else "data/returns_upgrade_binance_only.csv" if kind == "up" else "returns_prize_fade.csv"), index=False); real = np.prod(1 + r) - 1
        best = max(yrs(r, y2), key=yrs(r, y2).get); w0 = r[y2 != best]; print(f"  without {best}:", st(w0)); bl = np.random.default_rng(2); hv = {}
        for lev in (1, 2, 3):
            m = 0
            for _ in range(1000): i0 = bl.integers(0, len(r) - 20, 55); path = np.cumprod(1 + lev * np.concatenate([r[a:a + 20] for a in i0])); m += (path / np.maximum.accumulate(np.r_[1, path])[1:]).min() < .5
            hv[lev] = round(m / 10, 1)
        print("  leverage 2x", st(2 * r), "3x", st(3 * r), "| chance of a 50% fall within 3 years %", hv)
        for lab, kw in (("costs x2", {}), ("1 h late", dict(late=1)), ("6 h late", dict(late=6)), ("stop 25%", dict(stop=.25)), ("double size", dict(w=2 * w))): MULT[0] = 2. if "x2" in lab else 1.; r1, _ = roll(mat(z, kind, **{"w": w, **kw}), 5, y0, a0, G); MULT[0] = 1.; print(f"    {lab:12s}", st(r1), yrs(r1, y2))
        rng = np.random.default_rng(11); lk = []; fst = {i: int(np.argmax(np.isfinite(arr(i)[0]))) for i in z.i.unique()}
        for _ in range(40):
            q = z.copy()
            if kind == "up": q["h"] = np.clip(q.h + rng.choice([-1, 1], len(q)) * rng.integers(240, 1440, len(q)), 300, NH - 200)
            else: ii = rng.choice(list(fst), len(q)); q["h"] = np.array([fst[i] for i in ii]) + (q.age.values * rng.uniform(.9, 1.1, len(q))).astype(int); q["i"] = ii
            ok = (q.h.values > 300) & (q.h.values < NH - 200); ok &= np.array([bool(o) and np.isfinite(arr(int(i))[0][h]) and np.isfinite(arr(int(i))[0][h - 72 if kind == "up" else h]) for i, h, o in zip(q.i, q.h, ok)]); q = q[ok].copy()
            if kind == "up": q["ru72"] = [np.log(arr(int(i))[0][h] / arr(int(i))[0][h - 72]) - M[h] + M[h - 72] for i, h in zip(q.i, q.h)]
            lk.append(np.prod(1 + roll(mat(q.sort_values("h"), kind, w), 5, y0, a0, G)[0]) - 1)
        print("  LUCK total: mean", round(100 * np.mean(lk), 1), "95th", round(100 * np.quantile(lk, .95), 1), "share above real", np.mean(np.array(lk) >= real).round(3), "real", round(100 * real, 1), flush=True)
