"""New-venue listings (first daily candle on Coinbase, Upbit KRW, Bithumb KRW) of coins that already trade as a Binance perp: hedged and raw return of the perp from the next 00:00 UTC."""
import pathlib, sys, numpy as np, pandas as pd
H = pathlib.Path(__file__).parent; P = H.parents[1] / "round16/p2_data"; sys.path.insert(0, str(P)); import panel
v = pd.read_csv(H / "data/venue_first.csv", parse_dates=["first"]).dropna(); u = panel.universe(); u = u[(u.exchange == "binance") & ~u.not_a_coin]; sy = set(u.symbol); R = pd.read_parquet(H / "data/basket_1h.parquet").fillna(0); mk = (1 + R["41-100"]).cumprod(); out = []
for r in v.itertuples():
    s = next((c for c in (f"{r.coin}USDT", f"1000{r.coin}USDT", f"1000000{r.coin}USDT") if c in sy), None)
    if s is None: continue
    b = panel.load(s, "1h", "binance"); d = r.first.tz_localize("UTC").normalize() + pd.Timedelta(days=2 if r.venue == "bithumb" else 1)      # Bithumb days start 15:00 UTC the day before
    if (d - b.index[0]).days < 21 or d < pd.Timestamp("2020-06-01", tz="UTC"): continue
    o = b.open; i = o.index.searchsorted(d)
    if i + 24 * 31 >= len(o): continue
    f = P / f"binance/funding/{s}.parquet"; fr = pd.read_parquet(f).rate if f.exists() else pd.Series(0.0, index=o.index[:1]); m0 = mk.asof(d); q = dict(venue=r.venue, coin=r.coin, t=d, before=o.iloc[i] / o.iloc[max(i - 72, 0)] - 1)
    for k in (1, 3, 7, 14, 30): e = o.index[i + 24 * k]; g = o.iloc[i + 24 * k] / o.iloc[i] - 1; q[f"r{k}"] = g; q[f"x{k}"] = g - (mk.asof(e) / m0 - 1); q[f"f{k}"] = fr[(fr.index > d) & (fr.index <= e)].sum()
    out.append(q)
x = pd.DataFrame(out); x.to_csv(H / "out/venue_events.csv", index=False)
for n, g in x.groupby("venue"):
    print(n, len(g), "3 days before %+.1f%%" % (g.before.mean() * 100), " ".join(f"{k}d raw {g[f'r{k}'].mean()*100:+.1f} hedged {g[f'x{k}'].mean()*100:+.1f} med {g[f'x{k}'].median()*100:+.1f} t{g[f'x{k}'].mean()/g[f'x{k}'].std()*len(g)**.5:.1f} fund {g[f'f{k}'].mean()*100:+.1f} |" for k in (1, 3, 7, 14, 30))); print("   hedged 7d / 30d by year", (g.groupby(g.t.dt.year)[["x7", "x30"]].mean() * 100).round(1).assign(n=g.groupby(g.t.dt.year).size()).T.to_dict("list"))
