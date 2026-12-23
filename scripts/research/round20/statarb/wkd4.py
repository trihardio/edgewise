"""Weekend Snapback on another venue and earlier weekends: Hyperliquid stock/metal/oil perps, daily bars since October 2025. Anchor Saturday 00:00 UTC, look at
Sunday 00:00 (one day of wandering), trade against it there, close Monday 00:00 or Tuesday 00:00 UTC. Costs 0.15% a side."""
from wkd2 import *
H = HERE.parents[1]/"round19/frontier/data/hip3"; rows = []; first = {}
for f in sorted(H.glob("*.json")):
    j = json.loads(f.read_text()); b = pd.DataFrame(j["1d"], columns=list("tohlcv")).astype(float); b.index = pd.to_datetime(b.t, unit="ms", utc=True); first[f.stem[4:]] = str(b.index[0])[:10]; o = b.o.reindex(pd.date_range(b.index[0], b.index[-1], tz="UTC")); v = (b.v*b.c).reindex(o.index).rolling(5).mean().shift(1)
    for t in o.index[o.index.dayofweek == 5]:
        q = [o.get(t+pd.Timedelta(days=k), np.nan) for k in range(4)]; rows.append((t, f.stem[4:], q[1]/q[0]-1, q[2]/q[1]-1, q[3]/q[1]-1, v.get(t, np.nan)))
R = pd.DataFrame(rows, columns="w s dev mon tue liq".split()).dropna(subset=["dev", "mon"]); R = R[R.liq > 5e5]; R["med"] = R.groupby("w").dev.transform("median"); print("first bars", first); print("weekends", R.w.nunique(), "names", R.s.nunique())
cut = pd.Timestamp("2026-05-23", tz="UTC"); ix, P = load(); o2 = P["o"]; bin_ = []
for t in ix[(ix.dayofweek == 5) & (ix.hour == 0)]:
    k = ix.get_loc(t)
    if k+72 < len(ix) and k > 100: a = o2.iloc[k]; liq = P["qv"].iloc[k-97:k-1].mean()*24; bin_.append(pd.DataFrame(dict(w=t, dev=o2.iloc[k+24]/a-1, mon=o2.iloc[k+48]/o2.iloc[k+24]-1, tue=o2.iloc[k+72]/o2.iloc[k+24]-1, liq=liq)))
Bn = pd.concat(bin_).dropna(subset=["dev", "mon"]); Bn = Bn[(Bn.liq > 5e5) & (Bn.dev.abs() < .4)]; Bn["med"] = Bn.groupby("w").dev.transform("median")
for lab, q in (("Hyperliquid before 23 May 2026 (fresh)", R[R.w < cut]), ("Hyperliquid after", R[R.w >= cut]), ("Binance same rule", Bn)):
    for x in (.01, .02, .03, .05):
        z = q[q.dev.abs() >= x]; s = -np.sign(z.dev); out = []
        for e in ("mon", "tue"): p = s*z[e]-.003; g = p.groupby(z.w).mean(); out.append(f"{e} {p.mean()*1e4:5.0f}bp wk {g.mean()*1e4:5.0f} t {g.mean()/g.std()*len(g)**.5:4.1f} win {(p > 0).mean()*100:.0f}%")
        print(f"{lab:40s} |dev|>={x*100:.0f}% n {len(z)}/{z.w.nunique()}w", " | ".join(out)); log([("weekend_hl", f"{lab} {x}", "", "", "", "", len(z), "; ".join(out))])
