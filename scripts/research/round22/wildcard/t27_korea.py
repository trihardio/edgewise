"""SK Hynix against Samsung while Seoul is shut: does the gap that opens between their perps at night close when Seoul opens? Equal dollars each side, costs in, hour by hour, and on other venues."""
from t20_fresh import *
def pair(o1, o2, a0=12, s=9, e=10, x=14, thr=.01, cost=1.4e-3, days_=(0, 1, 2, 3)):
    """gap move from a0 to a0+s; fade it at a0+e, half the account each side; cost = whole round trip on the account (2 sides x 7 bp on each half)"""
    r = {}; z = pd.concat([o1, o2], axis=1, keys=["a", "b"])
    for f in z.index[(z.index.hour == a0) & z.index.dayofweek.isin(days_)]:
        try: q = [z.loc[f + k * H] for k in (0, s, e, x)]
        except KeyError: continue
        d = (q[1].a / q[0].a) - (q[1].b / q[0].b)
        if not np.isfinite(d) or abs(d) <= thr: continue
        g = (q[3].a / q[2].a) - (q[3].b / q[2].b)
        if np.isfinite(g): r[f] = -np.sign(d) * g / 2 - cost
    return pd.Series(r, dtype=float)
sh = lambda r: f"{r.mean()*1e4:+.0f}bp t {t(r):.1f} n{len(r)} won {(r>0).mean():.0%}" if len(r) > 4 else f"n{len(r)}"
if __name__ == "__main__":
    O, V, F = load(("KR_EQUITY",)); O = O.asfreq("h"); A, B = O.SKHYNIXUSDT, O.SAMSUNGUSDT; print("Binance", O.count().to_dict(), "first", O.apply(lambda c: str(c.first_valid_index())[:10]).to_dict())
    for thr in (.005, .01, .02, .03): print(f"Hynix v Samsung, gap over {thr:.1%}, on the account after 14bp: " + " | ".join(f"out {(12+x)%24:02d}h {sh(pair(A, B, x=x, thr=thr))}" for x in (11, 12, 13, 14, 16, 19)), flush=True)
    print("from the close of Seoul (07:00 UTC): " + " | ".join(f"over {q:.0%} {sh(pair(A, B, a0=7, s=14, e=15, x=19, thr=q))}" for q in (.01, .02, .03)))
    print("weekends: " + " | ".join(f"over {q:.0%} {sh(pair(A, B, a0=21, s=46, e=47, x=53, thr=q, days_=(4,)))}" for q in (.01, .02)))
    print("placebo, same clock in the middle of Seoul's day (fade 00:00-04:00, out 08:00): " + sh(pair(A, B, a0=0, s=4, e=5, x=8, thr=.01, days_=(0, 1, 2, 3, 4))))
    r = pair(A, B, thr=.01); print("by month bp", (r.groupby(r.index.to_period("M")).mean() * 1e4).round(0).to_dict())
    for lab, d, hr in (("mexc", W / "mexc", "h"),):
        P = {}
        for f in d.glob("*.parquet"):
            if any(k in f.stem.upper() for k in ("HYNIX", "SAMSUNG", "HYUNDAI")): x = pd.read_parquet(f).sort_values("time"); x.index = pd.to_datetime(x.time, unit="s"); P[f.stem] = fix(x.open.astype(float), x.close.astype(float)).loc[:"2026-12-23"]
        print(lab, {k: (str(v.index[0])[:10], len(v)) for k, v in P.items()}); K = [k for k in P if "HYNIX" in k.upper()]; S_ = [k for k in P if "SAMSUNG" in k.upper()]
        if K and S_:
            a, b = P[K[0]].asfreq("h"), P[S_[0]].asfreq("h"); [print(f"  {lab} over {q:.0%}: whole {sh(pair(a, b, thr=q))} | before Binance had them {sh((lambda r: r[r.index < O.index[0]])(pair(a, b, thr=q)))}") for q in (.01, .02)]
    P = {}
    for f in (W / "hl4").glob("*.parquet"):
        if any(k in f.stem.upper() for k in ("SKHX", "SKHY", "SMSN", "SAMSUNG", "HYUNDAI")): x = pd.read_parquet(f); x.index = pd.to_datetime(x.t, unit="ms"); P[f.stem] = fix(x.o, x.c)
    print("hl", {k: (str(v.index[0])[:10], len(v)) for k, v in P.items()}); K = [k for k in P if "SKH" in k.upper()]; S_ = [k for k in P if "SMSN" in k.upper() or "SAMSUNG" in k.upper()]
    for k in K[:2]:
        for q in S_[:2]: a, b = P[k].asfreq("4h"), P[q].asfreq("4h"); [print(f"  hl {k}/{q} over {w:.0%}: 12:00 to 20:00, fill 20:00, out 04:00: whole {sh(pair(a, b, s=8, e=8, x=16, thr=w))} | before 2 June {sh((lambda r: r[r.index < O.index[0]])(pair(a, b, s=8, e=8, x=16, thr=w)))}") for w in (.01, .02)]
