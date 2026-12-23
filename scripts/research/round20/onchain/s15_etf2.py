"""ETF flow, second look: the same test on a second publisher (bitbo.io table, all history in the page), and a tradable version: ETH perp long after inflow days, short after outflow days, entered 4, 8 or 12 hours after midnight UTC, held 24 hours."""
import json, re, sys, pathlib, numpy as np, pandas as pd
from lib import D, H, st, yr, log
T = H.parents[1] / "round19/trend/data"; f2 = D / "bitbo_flow.parquet"
if not f2.exists():
    s = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"); m = re.findall(r"getPreviousBusinessDay\((\d{13})\), truncate\((-?[\d.]+), ?\d\)", s[:s.index("getPreviousBusinessDay", len(s) // 2)] if False else s); best = {}
    for a, z in m: best.setdefault(int(a), float(z))                                              # the first chart on the page is the total
    v = pd.Series(best).sort_index(); v.index = pd.to_datetime(v.index, unit="ms"); v.to_frame("btc").to_parquet(f2)
v = pd.read_parquet(f2).btc; v.index = v.index.astype("datetime64[ns]"); j = json.load(open(D / "bg_etf.json")); f = pd.Series({pd.Timestamp(x["d"]): float(x["etfFlow"] or 0) for x in j}); f.index = f.index.astype("datetime64[ns]"); us = f.index
print("bitbo", len(v), v.index[0].date(), v.index[-1].date()); w = {}
for k in (0, 1, 2, 3): z = v.reindex(us); z = z.shift(-k); w[k] = round(float(f.corr(z)), 2)
print("correlation of BG day d with the bitbo row k US days later", w); k = max(w, key=w.get); g = v.reindex(us).shift(-k); print("used shift", k, "same sign", round(float((np.sign(f) == np.sign(g))[g.notna()].mean()), 2), {d: (round(f[d]), g[d]) for d in map(pd.Timestamp, ("2024-03-12", "2024-11-04", "2024-11-07", "2025-02-25"))})
c = ["binance:BTCUSDT", "binance:ETHUSDT", "binance:SOLUSDT"]; o, fu = (pd.read_parquet(T / f"p4_{n}.parquet", columns=c).astype(float).set_axis(["btc", "eth", "sol"], axis=1) for n in ("open", "fund"))
for x in (o, fu): x.index = x.index.tz_localize(None).astype("datetime64[ns]")
cf = fu.cumsum().shift(1); pr = lambda s: s.rolling(120, min_periods=40).rank(pct=True) - .5; rows = []; half = us[len(us) // 2 + 20]  # noqa: E731
for src, s in (("BG", f), ("bitbo", g), ("both agree", pd.Series(np.where(np.sign(pr(f)) == np.sign(pr(g)), np.sign(pr(f)), 0), us))):
    z = s if src == "both agree" else pr(s)
    for a in ("eth", "btc", "sol", "eth-btc"):
        out = []
        for h in (0, 4, 8, 12, 16):
            t0 = us + pd.Timedelta(days=1, hours=h); t1 = t0 + pd.Timedelta("1D"); ret = lambda q: o[q].reindex(t1).to_numpy() / o[q].reindex(t0).to_numpy() - 1 - (cf[q].reindex(t1).to_numpy() - cf[q].reindex(t0).to_numpy())  # noqa: E731
            r = pd.Series(ret("eth") - ret("btc") if a == "eth-btc" else ret(a), us); m = z.notna() & r.notna(); u, d = r[m & (z > 0)], r[m & (z < 0)]; t = (u.mean() - d.mean()) / np.sqrt(u.var() / len(u) + d.var() / len(d))
            p = np.sign(z).where(m, 0); gap = pd.Series(us, us).diff().dt.days.shift(-1).fillna(3); flat = (gap > 1) * 1.; tr = (p - p.shift(1).fillna(0) * (1 - flat.shift(1).fillna(0))).abs() + p.abs() * flat; x = (p * r.fillna(0) - .0007 * (2 if a == "eth-btc" else 1) * tr); L_ = (p.clip(lower=0) * r.fillna(0) - .0007 * tr / 2)
            e = st(x, 252); out.append(f"{h}h {(u.mean() - d.mean()) * 1e4:+.0f}bp t{t:+.1f} net {e['cagr']:.0f}%/{e['sh']:.2f}"); rows.append(dict(name=f"{src}|{a}|{h}h", **e, note=f"t {t:.1f}"))
            if h == 8 and a in ("eth", "eth-btc"): print("     ", src, a, "8h net by year", yr(x), "dd", e["dd"], "| halves", st(x[:half], 252)["sh"], st(x[half:], 252)["sh"], "| long leg", st(L_, 252)["sh"])
        print(f"{src:10s} {a:8s}", " ".join(out))
log("etf flow second source", rows)
