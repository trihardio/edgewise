"""Value of continuing: for each open trade, first closed bar where an event is true -> return from the next open to the trade's own exit
price (gross), in % and in that trade's R. Positive beyond 2x a round trip: add. Negative: cut. Design only. t by calendar quarter."""
from lib18 import *
m, f, P = setup(); U = m["liq"] | m["mid"]; RR = rules(m, P, U); idx = P["idx"]; O, C, Cf = P["O"], P["C"], P["Cf"]; n = len(idx)
X = m["X"]; br = m["br50"]; xr = X.pct_change(); ec = pd.read_csv(W1 / "cache/ecb.csv", index_col=0, parse_dates=True).usdidr.shift(1).reindex(idx, method="ffill")
ret = m["ret"].to_numpy(float); pc = np.vstack([Cf[:1], Cf[:-1]])
import json
arb = np.zeros_like(ret, bool); day = ((idx - w1.DAY0).days).to_numpy()
for j in range(ret.shape[1]):
    k = np.where(np.isfinite(C[:, j]))[0]
    if len(k) > 30: arb[k, j] = w1.lock_flags(day[k], *(P[x][k, j] for x in "OHLC"))[2]
nt = ~np.isfinite(C); halt = np.zeros_like(nt); act = pd.DataFrame(~nt).rolling(60, min_periods=60).mean().shift(5).to_numpy() > .98
halt[4:] = (nt[4:] & nt[3:-1] & nt[2:-2] & nt[1:-3] & nt[:-4]); back = np.zeros_like(nt); back[1:] = halt[:-1] & ~nt[1:]; mb = np.nan_to_num(ret) ; v = np.nan_to_num((P["R"] * m["V"].to_numpy(float))); v20 = pd.DataFrame(v).rolling(20).mean().shift(1).to_numpy()
W = lambda s: np.broadcast_to(np.nan_to_num(np.asarray(s, float)).astype(bool)[:, None], nt.shape)
x50, x20 = X.rolling(50).mean(), X.rolling(20).mean(); cr = lambda s: s & ~s.shift(1, fill_value=False)
EV = {"any day (day 5)": None, "br50<.50": W(br < .5), "br50<.40": W(br < .4), "br50<.30": W(br < .3), "br -.15 in 5d": W(br - br.shift(5) < -.15), "br -.25 in 10d": W(br - br.shift(10) < -.25),
    "IHSG<ma50": W(X < x50), "IHSG<ma20": W(X < x20), "bull off": W(~m["bull"]), "IHSG<ma200": W(X < X.rolling(200).mean()), "IHSG -3% day": W(xr < -.03), "IHSG -2% day": W(xr < -.02), "IHSG -5% 5d": W(X / X.shift(5) - 1 < -.05), "IHSG vol20 >1.5%": W(xr.rolling(20).std() > .015),
    "rupiah +1.5% 5d": W(ec / ec.shift(5) - 1 > .015), "rupiah +3% 20d": W(ec / ec.shift(20) - 1 > .03), "stock lower limit": arb, "stock -8% day": ret < -.08, "stock -5% & 3x value": (ret < -.05) & (v > 3 * v20), "stock +15% day": ret > .15, "stock back from 5d halt": back}
res = []; pyr = []
for rn, R in RR.items():
    T = trades(P, R, idx.searchsorted(pd.Timestamp("2005-01-01")), n); tr = R["ma"] if np.isinf(R["tr"]).any() else R["tr"]
    for t in T.itertuples():
        d = np.arange(t.e, t.x - 1)                    # decision closes with a next open before the trade's own exit fill
        if len(d) == 0: continue
        cr1 = 3 * t.at / t.raw; go = lambda s: (t.xp / O[s + 1, t.j] - 1) if np.isfinite(O[s + 1, t.j]) else np.nan
        for en, E in EV.items():
            h = [t.e + 5] if E is None and t.e + 5 < t.x - 1 else ([] if E is None else d[E[d, t.j]][:1])
            for s in h: g = go(s); res.append((rn, en, idx[s], t.j, s - t.e, g, g * O[s + 1, t.j] / t.raw / cr1, Cf[s, t.j] < t.raw))
        up = (Cf[d, t.j] - t.raw) / (3 * t.at); ln = tr[d, t.j] > t.raw
        for kk in (.5, 1, 1.5, 2, 3, 4):
            for tag, q in (("free", up >= kk), ("line>cost", (up >= kk) & ln)):
                s = d[q][:1]
                if len(s): g = go(s[0]); w = O[s[0] + 1, t.j] / tr[s[0], t.j] - 1 if np.isfinite(tr[s[0], t.j]) else np.nan; pyr.append((rn, kk, tag, idx[s[0]], t.j, s[0] - t.e, g, w))
A = pd.DataFrame(res, columns="rule ev d j age g gr under".split()); B = pd.DataFrame(pyr, columns="rule k tag d j age g w".split()); A.to_parquet("cache/ev.parquet"); B.to_parquet("cache/pyr.parquet")
def cell(q):
    o = odd(q.d); z = q.groupby(q.d.dt.to_period("Q")).g.agg(["sum", "size"]); r = z["sum"] / z["size"].mean(); return [len(q), 100 * q.g[o].mean(), 100 * q.g[~o].mean(), 100 * q.g.median(), r.mean() / r.std() * len(r) ** .5]
out = [[e] + cell(A[A.ev == e]) + sum([[100 * A.g[(A.ev == e) & (A.rule == r)].mean()] for r in RR], []) + [100 * A.g[(A.ev == e) & A.under].mean()] for e in EV if (A.ev == e).sum() > 10]
M = pd.DataFrame(out, columns="event n odd even med tQ v10 alt calm losers".split()).round(1); M.to_csv("out/map2_events.csv", index=False); print(M.to_string(index=False))
out = [[r, k, tg] + cell(q) + [q.age.median(), 100 * q.w.median()] for (r, tg, k), q in B.groupby(["rule", "tag", "k"])]
M = pd.DataFrame(out, columns="rule k tag n odd even med tQ age linedist".split()).round(1); M.to_csv("out/map2_pyramid.csv", index=False)
