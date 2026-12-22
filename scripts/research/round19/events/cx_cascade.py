"""Liquidation cascades: basket of the 41-100th and 1-40th most traded perps falls hard in 4 hours. Buy the basket at the next hour's open, hold. No stop. Cost 0.30% (alts, both sides); funding ignored (days, not weeks)."""
import pathlib, sys, numpy as np, pandas as pd
H = pathlib.Path(__file__).parent; P = H.parents[1] / "round16/p2_data"; sys.path.insert(0, str(P)); import panel
rk = panel.ranks(); rk = rk[rk.exchange == "binance"]; t = pd.date_range("2020-02-01", "2026-11-30 23:00", freq="h", tz="UTC"); res = {}
for tier in ("1-40", "41-100"):
    q = rk[rk.tier == tier]; num, den, onum = np.zeros(len(t)), np.zeros(len(t)), np.zeros(len(t))
    for s, g in q.groupby("symbol"):
        try: b = panel.load(s, "1h")[["open", "close"]].reindex(t)
        except Exception: continue
        c = b.close.ffill(limit=2); r = c.pct_change(fill_method=None).values; per = t.tz_localize(None).to_period("M"); ok = np.isin(per.astype("int64"), pd.PeriodIndex(g.month.dt.tz_localize(None), freq="M").astype("int64")) & np.isfinite(r)
        num[ok] += np.clip(r[ok], -.6, 1.5); den[ok] += 1; print(".", end="", flush=True) if hash(s) % 60 == 0 else None
    res[tier] = pd.Series(num / np.maximum(den, 1), index=t)
R = pd.DataFrame(res); R.to_parquet(H / "data/basket_1h.parquet"); print()
b = pd.read_parquet(P / "binance/1h/BTCUSDT.parquet").close.reindex(t).ffill(); R["BTC"] = b.pct_change()
for k in R:
    e = (1 + R[k].fillna(0)).cumprod(); r4 = e / e.shift(4) - 1
    for th in (-.06, -.09, -.12, -.16):
        if k == "BTC": th = th * .6
        w = np.where(r4 <= th)[0]; ev = []; [ev.append(i) for i in w if not ev or i - ev[-1] >= 72]
        ev = np.array([i for i in ev if i + 170 < len(e)]); z = {h: e.values[ev + h] / e.values[ev] - 1.003 for h in (4, 12, 24, 72, 168)}; y = t[ev].year
        print(k, f"{th:.3f} n{len(ev)}", " ".join(f"{h}h {v.mean()*100:+.1f}/{np.median(v)*100:+.1f} t{v.mean()/v.std()*len(v)**.5:.1f}" for h, v in z.items()), "24h by yr", {int(a): round(z[24][y == a].mean() * 100, 1) for a in np.unique(y)})
