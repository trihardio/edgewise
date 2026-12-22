"""The NO book as an account. Each 1 January pick the cell with the best event t-value so far, trade it for the year. Both samples together (half of all days). Stake 1.5% of equity an event, money locked until payout, nothing borrowed."""
import heapq, itertools, numpy as np, pandas as pd
r = pd.concat([pd.read_parquet(f) for f in ("data/pm_no.parquet", "data/pm_all4_no.parquet")]).drop_duplicates(["id", "ts"]); r = r[(r.k7 >= 3) & (r.name0 == "Yes")]; r["base"] = (1 - r.no_px).fillna(1 - r["last"] + .03); r["tin"] = r.no_t.fillna(r.ts + 3 * 86400)
BAND = {"5-10": (.05, .1), "10-20": (.1, .2), "20-35": (.2, .35), "20-50": (.2, .5), "35-50": (.35, .5), "5-35": (.05, .35), "5-50": (.05, .5), "2-10": (.02, .1)}; HZ = {"any": (2, 999), "10-45d": (10, 45), "2-10d": (2, 10)}; KIND = ("all", "alone", "multi"); MC = (200, 1000, 5000)
# taker fee rate by family, read from open markets on 2026-12-22. Old markets carry no label: charged the dearest rate unless OLD is changed
FEE, OLD = {"politics_elections_fees": .05, "tech_fees": .05, "finance_prices_fees": .05, "general_fees": .05, "sports_fees": .05, "sports_fees_v2": .05, "sports_fees_v3": .05, "politics_fees": .01, "crypto_fees_v2": .01, "crypto_fees": .01, "economics_fees": .01, "culture_fees": .01, "weather_fees": .01, "mentions_fees": .01, "zero_fees": 0.}, .05
def cell(b, h, k, m, side="no"):
    lo, hi = BAND[b]; a, c = HZ[h]; z = r[(r["last"] >= lo) & (r["last"] < hi) & (r.H >= a) & (r.H < c) & (r.cum >= m)]
    if k != "all": z = z[z.neg == (k == "multi")]
    return z.sort_values("ts").groupby("id").head(1).groupby("ev").head(3)
def roi(z, extra=0.):
    p = (z.base + extra).clip(.03, .995); f = z.fee.map(FEE).fillna(OLD) * p * (1 - p); return (1 - z.win - p - f) / (p + f)
def score(z, before):
    z = z[(z.tout < before)]; g = roi(z).groupby(z.ev).mean(); return g.mean() / g.std() * len(g) ** .5 if len(g) >= 60 else -9
def account(z, extra=0., stake=.015, t0="2025-01-01", t1="2026-12-22"):
    n = z.groupby("ev").id.transform("size"); eq, busy, h, ev, use = 1., 0., [], [], []
    for t, te, q, k in sorted(zip(z.tin, np.maximum(z.tout, z.tin + 3600), roi(z, extra), n)):
        while h and h[0][0] <= t: x, s, g = heapq.heappop(h); busy -= s; eq += g; ev.append((x, eq))
        s = stake * eq / k
        if busy + s <= eq: heapq.heappush(h, (te, s, s * q)); busy += s
        use.append(busy / eq)
    while h: x, s, g = heapq.heappop(h); eq += g; ev.append((x, eq))
    s = pd.Series([e for _, e in ev], pd.to_datetime([x for x, _ in ev], unit="s")).resample("D").last().reindex(pd.date_range(t0, t1)).ffill().fillna(1.); return s, np.mean(use)
def rep(s, nm, use=0):
    q = s.pct_change().fillna(s.iloc[0] - 1); y = q.groupby(q.index.year).apply(lambda x: (1 + x).prod() - 1); yrs = len(s) / 365.25; print(f"{nm:38s} cagr {s.iloc[-1] ** (1 / yrs) - 1:6.1%} sh {q.mean() / (q.std() + 1e-12) * 365 ** .5:5.2f} dd {(1 - s / s.cummax()).max():5.1%} used {use:.0%} | " + " ".join(f"{a}:{b * 100:.1f}" for a, b in y.items())); return q
if __name__ == "__main__":
    M = {c: cell(*c) for c in itertools.product(BAND, HZ, KIND, MC)}; print(len(M), "cells")
    parts = []
    for y in (2025, 2026):
        cut = pd.Timestamp(f"{y}-01-01").timestamp(); sc = {c: score(z, cut) for c, z in M.items()}; top = sorted(sc, key=sc.get)[::-1][:5]; print(y, "best so far:", [("/".join(map(str, c)), round(sc[c], 2)) for c in top])
        for i, c in enumerate(top[:1]): z = M[c]; z = z[(z.ts >= cut) & (z.ts < cut + 365 * 86400)]; parts.append(z); g = roi(z).groupby(z.ev).mean(); print("   next year:", len(g), "events, roi", round(g.mean() * 100, 2), "%, t", round(g.mean() / g.std() * len(g) ** .5, 2))
    Z = pd.concat(parts)
    for x in (0., .01, .02): s, u = account(Z, x); q = rep(s, f"rolling pick, +{x * 100:.0f}c worse", u); q.to_csv("data/pm_roll.csv") if x == 0 else 0
    for c in (("5-50", "any", "all", 200), ("5-35", "any", "all", 1000), ("20-50", "any", "all", 200), ("5-35", "10-45d", "all", 1000)):
        for t0 in ("2024-01-01",):
            for x in (0., .02): z = M[c]; s, u = account(z[z.ts > pd.Timestamp(t0).timestamp()], x, t0=t0); rep(s, "/".join(map(str, c)) + f" +{x * 100:.0f}c", u)
    a = [score(z, 9e18) for z in M.values()]; print("all cells t over everything: median", round(np.median(a), 2), "share above 0", np.mean(np.array(a) > 0).round(2))
