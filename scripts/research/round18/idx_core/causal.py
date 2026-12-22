"""Recompute signals, the size scale and the shock flag on data cut at 12 random signal days (design). Expect 0 mismatches. Also mean R by resmom third."""
from layers import *
m, f, P = setup(); U = m["liq"] | m["mid"]; RR = rules(m, P, U); idx = P["idx"]; c = context(m, f, P, RR); K = {r: layer_kw("size resmom ramp & cut shock .5", c, P, R, r, None) for r, R in RR.items()}
rng = np.random.default_rng(5); d = np.where(RR["v10"]["s"].any(1) | RR["calm"]["s"].any(1))[0]; d = np.sort(rng.choice(d[d > 1500], 12, replace=False)); bad = n = 0
for t in d:
    q = {k: (v.iloc[:t + 1] if hasattr(v, "iloc") else v) for k, v in m.items() if k in "OHLCVRDX"}; f2 = feats(q); P2 = prep(q); R2 = rules(q, P2, q["liq"] | q["mid"]); c2 = context(q, f2, P2, R2)
    for r in RR:
        k2 = layer_kw("size resmom ramp & cut shock .5", c2, P2, R2[r], r, None); s = RR[r]["s"][t]; n += 1
        bad += int((R2[r]["s"][t] != s).any()) + int(not np.allclose(k2["rs"][t, s], K[r]["rs"][t, s], atol=2e-3)) + int(bool(k2["cut"][t]) != bool(K[r]["cut"][t])) + int(not np.allclose(R2[r]["tr"][t, s], RR[r]["tr"][t, s], rtol=1e-5))
print("cells", n, "mismatches", bad)
a, b = idx.searchsorted(pd.Timestamp("2005-01-01")), len(idx)
for r, R in RR.items():
    T = trades(P, R, a, b); q = trail_pct(c["st"]["resmom"], R["s"])[T.s, T.j]; g = np.digitize(q, [1 / 3, 2 / 3, .9]); o = odd(idx[T.e.to_numpy()])
    print(r, [(int((g == i).sum()), round(T.r[g == i].mean(), 2), round(T.r[(g == i) & o].mean(), 2), round(T.r[(g == i) & ~o].mean(), 2)) for i in range(4)], "(n, mean R, odd, even) for bottom, middle, top third to 90%, top tenth")
