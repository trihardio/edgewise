"""The frozen rule of part eight minute by minute (Binance copper, one-minute quotes, 2 November to 23 December): what is left when the order arrives 1, 5, 15, 30 or 60 minutes later? truev_min.py"""
from truev3 import *
x = markets(); v = index(x); v[pd.Timestamp("2026-12-23")] = np.log(1028.85); v = v.sort_index(); f = fair8(v, first=2)
c = pd.read_parquet(D / "data/perp_COPPERUSDT.parquet")["close"]; c.index = c.index + pd.Timedelta(minutes=1); full = pd.date_range(c.index[0], c.index[-1], freq="min"); print("copper minutes", len(c), "of", len(full), "unchanged", round((c.diff() == 0).mean(), 2)); c = np.log(c.reindex(full).ffill())
q = pd.read_parquet(D / "data/truev_min.parquet"); L = pd.read_parquet(D / "data/list_KXTRUEV.parquet").drop_duplicates("t").set_index("t"); days = list(v.index); R = []
for t, g in q.groupby("t"):
    m = L.loc[t]; d = pd.to_datetime(m.event.split("-")[1], format="%y%b%d"); i = days.index(d) if d in days else -1
    if i < 2 or d < pd.Timestamp("2026-11-04"): continue
    k = pd.date_range(d + pd.Timedelta(hours=1, minutes=12), d + pd.Timedelta(hours=28, minutes=58), freq="min"); g = g.drop_duplicates("ts").set_index(pd.to_datetime(g.drop_duplicates("ts").ts, unit="s")).sort_index(); a = g[["bid", "ask"]].reindex(k.union(g.index)).ffill().reindex(k); a["vol"] = g.vol.reindex(k).fillna(0.)
    h = (k - d).total_seconds() // 3600; e = f[f.d == d].set_index("tau"); late = h >= 15; hr = pd.Timedelta(hours=22); at = lambda s: c.reindex(s).to_numpy(); w = e.w.iloc[0]
    now = at(np.minimum(k, pd.Timestamp(d) + hr)); F = np.where(late, v.iloc[i - 1] - w * at([days[i - 1] + hr])[0], v.iloc[i - 2] - w * at([days[i - 2] + hr])[0]) + w * now
    a["P"] = norm.cdf((F - np.log(m.strike)) / e.s.reindex(h).to_numpy()); a["t"], a["d"], a["yes"] = t, d, float(m.result == "yes"); a["k"] = np.arange(len(a)); a["h"] = h; R.append(a.reset_index(names="time"))
a = pd.concat(R, ignore_index=True); a = a[a.P.notna()]; a["c"] = a.d; a.astype({"bid": "float32", "ask": "float32", "P": "float32", "vol": "float32"}).to_parquet(D / "data/truev_minpanel.parquet"); print("rows", len(a), "markets", a.t.nunique(), "days", a.d.nunique(), a.d.min().date(), a.d.max().date()); G = a.groupby("t")
two = a[(a.bid > 0) & (a.ask < 1) & (a.h < 24)]; print("log loss middle/copper by hour", {f"{lo}-{hi}": (round(loss((z.bid + z.ask) / 2, z.yes).mean(), 3), round(loss(z.P, z.yes).mean(), 3), round(100 * (z.ask - z.bid).median())) for lo, hi in ((1, 3), (4, 8), (9, 14), (15, 19), (20, 23)) for z in [two[two.h.between(lo, hi)]]})
for ed in (.05, .1):
    for hs in ((1, 23), (1, 14), (15, 23)):
        z = a[a.h.between(*hs)]; print(f"-- edge {ed} hours {hs}")
        for n in (0, 1, 5, 15, 30, 60):
            a["bid1"], a["ask1"] = G.bid.shift(-n), G.ask.shift(-n); z = a[a.h.between(*hs)]; b = bets(z, ed, p="P", late=True); line(f"   any price {n} min later", b)
            if n: s = bets(z, ed, p="P"); j = b.merge(s[["t", "cost"]], on="t", suffixes=("", "0")); line(f"   only if not dearer, {n} min later", j[j.cost <= j.cost0 + 1e-9])
