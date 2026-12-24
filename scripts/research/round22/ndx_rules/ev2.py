"""Controls for the second-Friday night: same stocks on other Fridays and other nights; second and third in line; leavers short; median, worst, by year; trigger limits"""
from ev1 import *
f = pd.read_parquet(D / "ev1.parquet"); f["fri"] = [[h for h in range(0, 23) if s + 1 + h < T and pd.Timestamp(days[s + h]).dayofweek == 4 and days[s + h].astype("datetime64[M]") == days[s].astype("datetime64[M]") + 1] for s in f.s]
one = f[f["rank"] == 1]; nx = lambda i, s, h: N[i][h] - on[s + 1 + h]
for k in (1, 2, 3):
    g = f[f["rank"] == k]; print("rank", k, " | ".join(f"Friday {q+1}: " + tstat([nx(i, s, fr[q]) for i, s, fr in zip(g.index, g.s, g.fri) if len(fr) > q]) for q in range(4)), "| all other nights", tstat([nx(i, s, h) for i, s, H in zip(g.index, g.s, g.h) for h in range(0, 20) if h != H and s + 1 + h < T]))
print("raw (not v QQQ) rank 1:", tstat([N[i][h] for i, h in zip(one.index, one.h)]), "median", round(100 * one.night.median(), 2), "worst", (100 * one.night).nsmallest(4).round(1).tolist(), "best", (100 * one.night).nlargest(8).round(1).tolist())
print("by year", " ".join(f"{y}:{100*x.sum():+.1f}" for y, x in one.groupby("y").night)); print("without the best 3", tstat(one.night.sort_values().values[:-3]))
low = pd.read_parquet(D / "low.parquet"); low = low[~low.t.isin(["WBD", "CRWD", "ORLY", "NWSA", "SMCI", "CERN", "LLTC", "SPLS"]) & (low.t != "FTNT")]
for lim in (8.5, 9, 9.5, 10): S = set(low.s[(low.w1 < 10) & (low.w2 < lim)]); print("second month-end under", lim, "bp:", tstat(one[one.s.isin(S)].night), "| the other months", tstat(one[~one.s.isin(S)].night))
r = low.sort_values("w2").groupby("s").first().reset_index(); r["h"] = [secfri(s) for s in r.s]; r["nt"] = [ON[s + 1 + h, n] - on[s + 1 + h] if s + 1 + h < T else np.nan for s, h, n in zip(r.s, r.h, r.n)]; print("lightest flagged member that night:", tstat(r.nt)); print(" ".join(f"{d[2:7]}:{t}{100*x:+.1f}" for d, t, x in zip(r.d, r.t, r.nt)))
ev = events(); ev = ev[(ev.a > 25) & (ev.n >= 0) & ~ev.spin]; ev["nt"] = [ON[a, n] - on[a] for a, n in zip(ev.a, ev.n)]; ev["yy"] = ev.eff.str[:4].astype(int)
for (k, sd, dl), g in ev[ev.yy >= 2015].groupby(["kind", "side", "deal"]): print("named", k, sd, "deal" if dl else "", tstat(g.groupby("a").nt.mean()))
x = ev[(ev.kind == "swap") & (ev.yy >= 2015)]; print("weekday of notices during the year", x.groupby("a").first().index.map(lambda a: pd.Timestamp(days[a - 1]).day_name()[:3]).value_counts().to_dict()); print(ev[ev.kind == "fast"][["ann", "t", "nt"]].values.tolist())
