"""Venue Fade on days nobody has used: entries from 1 to 24 December 2026, after the test's data end.  The live version against the average of all 128."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import env, itertools, re
import numpy as np, pandas as pd
D0, NOW = pd.Timestamp("2026-12-01"), pd.Timestamp("2026-12-24 08:00"); ms = lambda t: int(t.timestamp() * 1000)
V = pd.read_csv(env.ROOT / "scripts/research/round19/events/data/venue_first.csv", parse_dates=["first"]); V = V[V["first"] >= "2026-11-28"]
V = pd.concat([V, pd.DataFrame([["upbit", "DIA", pd.Timestamp("2026-12-23")], ["bithumb", "DGAI", pd.Timestamp("2026-12-22 15:00")]], columns=V.columns)])
info = {s["symbol"]: s["onboardDate"] for s in env.get("https://fapi.binance.com/fapi/v1/exchangeInfo")["symbols"] if s["status"] == "TRADING" and s.get("quoteAsset") == "USDT" and s.get("contractType") == "PERPETUAL"}
B2S = {}
for s in info: B2S.setdefault(re.sub(r"^(1000000|1000|1M)(?=[A-Z])", "", s[:-4]), []).append(s)
F = pd.read_parquet(env.HERE / "data/funding.parquet"); F["h"] = pd.to_datetime((F.t // 1000 / 3600).round() * 3600, unit="s")
days = pd.read_parquet(env.HERE / "data/days.parquet"); print("days columns", days.columns.tolist(), len(days))
tcol = next(c for c in days.columns if str(days[c].dtype).startswith("datetime") or c in ("t", "day")); days["d"] = pd.to_datetime(days[tcol], unit="ms") if days[tcol].dtype.kind in "if" else pd.to_datetime(days[tcol]).dt.tz_localize(None)
vcol = next(c for c in days.columns if c in ("qv", "quote_volume", "turnover")); O = days.pivot_table(index="d", columns="sym", values="open"); Q = days.pivot_table(index="d", columns="sym", values=vcol)
med = Q[(Q.index >= D0 - pd.Timedelta(days=30)) & (Q.index < D0)]; med = med.loc[:, med.notna().sum() >= 15].median().sort_values(ascending=False); basket = list(med.index[40:100]); print("hedge basket", len(basket), basket[:5])
E = []
for ven, c, f in V.itertuples(index=False):
    e = f.normalize() + pd.Timedelta(days=2 if ven == "bithumb" else 1)
    for s in B2S.get(c, []):
        if pd.Timestamp(info[s], unit="ms") > e - pd.Timedelta(days=21) or e < D0 or e > NOW: print("  left out", ven, s, e.date(), "too young" if e >= D0 else "before December"); continue
        k = env.get("https://fapi.binance.com/fapi/v1/klines", symbol=s, interval="1h", startTime=ms(e - pd.Timedelta(hours=72)), endTime=ms(NOW) - 1, limit=1000)
        b = pd.DataFrame([[float(x) for x in r[:8]] for r in k], columns="t o h l c v ct q".split()); b.index = pd.to_datetime(b.t, unit="ms"); pre, post = b[b.index < e], b[b.index >= e]
        if len(post) == 0 or pre.q.sum() < 3e6: print("  left out", ven, s, e.date(), round(pre.q.sum() / 1e6, 1), "m in 3 days"); continue
        o = np.append(post.o.to_numpy(), post.c.iloc[-1]); hi = post.h.to_numpy(); r = F[F.sym == s].groupby("h").rate.sum().reindex(post.index.append(pd.DatetimeIndex([post.index[-1] + pd.Timedelta(hours=1)]))).fillna(0).to_numpy(copy=True); r[0] = 0
        E.append((e, ven[0].upper(), s, pre.c.iloc[-1] / pre.o.iloc[0] - 1, pre.q.sum(), o, hi, np.cumsum(r * o / o[0])))
    if c not in B2S: print("  no perp:", ven, c)
E.sort(key=lambda x: (x[0], -x[4])); hb = O[[c for c in basket if c in O]].ffill()
def path(ev, H, hed, stop):
    e, _, s, _, _, o, hi, f = ev; n = min(H * 24, len(o) - 1); v = 1 - o[:n + 1] / o[0] + f[:n + 1]; hit = np.where(hi[:n] >= 1.3 * o[0])[0] if stop else []; done = n == H * 24
    if len(hit): k = hit[0] + 1; px = max(1.3 * o[0], o[hit[0]]) * 1.01; v = v[:k + 1].copy(); v[k] = 1 - px / o[0] + f[k]; n, done = k, True
    v = v - .0015; v[-1] -= .0015 * (1 - v[-1]) * done
    if hed:
        d = [min(e + pd.Timedelta(days=int(np.ceil(x / 24))), hb.index[-1]) for x in range(0, n + 1)]; g = (hb.loc[d] / hb.loc[e]).mean(axis=1).to_numpy() - 1
        v = v + g - .001 - .0003 * np.arange(n + 1) / 24; v[-1] -= .001 * done
    return v
G = list(itertools.product(("B", "U", "UB", "UBC"), (3, 7, 14, 30), (True, False), (True, False), (True, False))); R = {}
for g in G:
    pos, tot = [], 0.
    for ev in E:
        if ev[1] not in g[0] or (g[4] and ev[3] <= .1): continue
        pos = [p for p in pos if p[1] > ev[0]]
        if any(p[0] == ev[2] for p in pos) or len(pos) >= 10: continue
        v = path(ev, *g[1:4]); pos.append((ev[2], ev[0] + pd.Timedelta(hours=len(v) - 1))); tot += .1 * v[-1]
    R[g] = 100 * tot
print("events", len(E))
for ev in E: print(ev[0].date(), ev[1], ev[2], "jump", round(100 * ev[3], 1), "| short to now or 14 days, hedged, stop:", round(100 * path(ev, 14, True, True)[-1], 1), "% funding", round(100 * ev[7][min(336, len(ev[7]) - 1)], 1))
r = pd.Series(R); print("1 to 24 December, % of the account: live version", round(r[("UBC", 14, True, True, False)], 2), "| average of 128", round(r.mean(), 2), "| best, worst", round(r.max(), 2), round(r.min(), 2), "| above 0:", int((r > 0).sum()))
print("2027 version (Upbit+Bithumb, 3 days)", round(r[("UB", 3, True, True, False)], 2))
