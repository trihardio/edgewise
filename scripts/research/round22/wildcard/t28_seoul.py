"""Seoul Night Pair, strict: signal four hours (Hyperliquid) or one hour (Binance) before the fill, dearer fees, funding, legs apart, settings chosen from earlier nights only."""
from t27_korea import *
def nights(z, a0, s, e, x, thr, side_cost, fund=None):
    """per night: account return (half each side), and what each leg added before cost"""
    r = {}
    for f in z.index[(z.index.hour == a0) & (z.index.dayofweek < 4)]:
        try: q = [z.loc[f + k * H] for k in (0, s, e, x)]
        except KeyError: continue
        d = q[1].a / q[0].a - q[1].b / q[0].b
        if not np.isfinite(d) or not np.isfinite(q[3].a / q[2].a) or not np.isfinite(q[3].b / q[2].b): continue
        if abs(d) <= thr: r[f] = (0., 0., 0., 0); continue
        p = -np.sign(d); la, lb = p * (q[3].a / q[2].a - 1) / 2, -p * (q[3].b / q[2].b - 1) / 2; fu = 0 if fund is None else (p * fund.a.loc[f + (e + 1) * H:f + x * H].sum() - p * fund.b.loc[f + (e + 1) * H:f + x * H].sum()) / 2
        r[f] = (la + lb - fu - 2 * side_cost, la, lb, 1)
    return pd.DataFrame(r, index=["r", "hynix", "samsung", "on"]).T
def tell(lab, x):
    y = x[x.on == 1]; r = x.r; c = (1 + r).cumprod(); yrs = (x.index[-1] - x.index[0]).days / 365.25
    print(f"{lab}: nights traded {len(y)} of {len(x)}, mean {y.r.mean()*1e4:+.0f}bp median {y.r.median()*1e4:+.0f} t {t(y.r):.1f} won {(y.r>0).mean():.0%} worst {y.r.min()*100:.1f}% | Hynix leg {y.hynix.mean()*1e4:+.0f}bp Samsung leg {y.samsung.mean()*1e4:+.0f}bp | {(c.iloc[-1]**(1/yrs)-1)*100:.0f}% a year, sharpe {r.mean()/r.std()*(len(r)/yrs)**.5:.1f}, fall {(1-c/c.cummax().clip(lower=1)).max()*100:.1f}%", flush=True)
def roll(M, first):
    M = M.dropna(how="all").fillna(0); o = {}
    for i in range(first, len(M)): q = M.iloc[:i]; sc = (q.mean() / q.std()).replace([np.inf, -np.inf], np.nan).fillna(-9); o[M.index[i]] = M.iloc[i][sc.nlargest(3).index].mean()
    r = pd.Series(o); return pd.DataFrame({"r": r, "hynix": 0., "samsung": 0., "on": (r != 0).astype(int)})
if __name__ == "__main__":
    P = {}
    for k in ("xyz_SKHX", "xyz_SMSN"): x = pd.read_parquet(W / f"hl4/{k}.parquet"); x.index = pd.to_datetime(x.t, unit="ms"); P[k] = fix(x.o, x.c).asfreq("4h")
    h = pd.concat([P["xyz_SKHX"], P["xyz_SMSN"]], axis=1, keys=["a", "b"]).dropna(); fresh = lambda x: x[x.index < "2026-06-02"]
    for thr in (.005, .01, .02):
        for lab, s, e, x in (("signal 16:00 fill 20:00 out 04:00", 4, 8, 16), ("signal 16:00 fill 20:00 out 08:00", 4, 8, 20), ("signal 20:00 = fill, out 04:00", 8, 8, 16)):
            z = nights(h, 12, s, e, x, thr, 1.4e-3); tell(f"HL over {thr:.1%} {lab} 14bp a side", z); tell("      before 2 June 2026 (fresh)", fresh(z))
    V_ = {(a0, thr, x): nights(h, a0, s, 20 - a0, x + 24 - a0, thr, 1.4e-3).r for a0, s in ((8, 8), (12, 4)) for thr in (.005, .01, .015, .02) for x in (0, 4, 8)}; M = pd.DataFrame(V_); on = M.replace(0, np.nan).mean(); print("HL grid of", M.shape[1], "positive", (on > 0).mean(), "median a trade", round(on.median() * 1e4)); r = roll(M, 30); tell("HL ROLLING best 3 of earlier nights", r); r.r.to_frame().to_parquet(W / "t28_hl.parquet")
    O, V, F = load(("KR_EQUITY",)); b = pd.concat([O.SKHYNIXUSDT, O.SAMSUNGUSDT], axis=1, keys=["a", "b"]).asfreq("h"); f_ = pd.concat([F.SKHYNIXUSDT, F.SAMSUNGUSDT], axis=1, keys=["a", "b"]).asfreq("h").fillna(0)
    for thr in (.005, .01, .02): tell(f"Binance over {thr:.1%} signal 21:00 fill 22:00 out 02:00, 8bp a side, funding in", nights(b, 12, 9, 10, 14, thr, 8e-4, f_)); tell("      14bp a side", nights(b, 12, 9, 10, 14, thr, 1.4e-3, f_))
    V_ = {(a0, thr, e, x): nights(b, a0, e - 1 - a0, e - a0, x + 24 - a0, thr, 8e-4, f_).r for a0 in (7, 11, 12) for thr in (.005, .01, .015, .02) for e in (20, 22) for x in (0, 2, 4, 7)}; M = pd.DataFrame(V_); on = M.replace(0, np.nan).mean(); print("Binance grid of", M.shape[1], "positive", (on > 0).mean(), "median a trade", round(on.median() * 1e4)); r = roll(M, 20); tell("Binance ROLLING best 3 of earlier nights", r); r.r.to_frame().to_parquet(W / "t28_bin.parquet")
