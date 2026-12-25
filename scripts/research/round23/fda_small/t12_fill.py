"""Was the opening price there? LSE Data minute bars of a random 90 of the events since 2017: the average of the first 1, 5 and 15 minutes against Yahoo's opening, all as a share of that day's close. Reads the free key as the app does; prints no key."""
from bad_news import *; import time
sys.path.insert(0, str(RS.parents[1] / "src")); from lemma.data import lse
d = events(); d = d[(d.y >= 2017) & (d.f2 < .5) & (SRC[d.j.values] == 1)].sample(90, random_state=7).sort_values("k"); YS_ = np.load(F19 / "meta.npz")["YS"]; f = W / "min.parquet"; rows = []
if not f.exists():
    for j, k, et in zip(d.j, d.k, d.et):
        s, day = YS_[j], pd.Timestamp(days[k]); a = pd.Timestamp(f"{day.date()} 08:00", tz="America/New_York").tz_convert("UTC"); b = pd.Timestamp(f"{day.date()} 16:00", tz="America/New_York").tz_convert("UTC")
        for n in range(12):
            x = None
            try: x = lse._lse_bars(("us_stocks", s), f"NASDAQ:{s}", "1m", a.strftime("%Y-%m-%dT%H:%M:%SZ"), b.strftime("%Y-%m-%dT%H:%M:%SZ"), 1000); break
            except Exception as e:
                if "calls a minute" in str(e): time.sleep(8); continue
                print(s, day.date(), type(e).__name__, str(e)[:80], flush=True); break
        time.sleep(1.2)
        if x is None: continue
        x = x.reset_index(); x["j"], x["k"] = j, k; rows.append(x)
    pd.concat(rows).to_parquet(f)
m = pd.read_parquet(f); m["t"] = m.time.dt.tz_convert("America/New_York"); m["mi"] = m.t.dt.hour * 60 + m.t.dt.minute - 570; o = []
for (j, k), g in m.groupby(["j", "k"]):
    g = g.sort_values("mi"); r = g[(g.mi >= 0) & (g.mi < 390)]
    if len(r) < 20: continue
    c = r.close.iloc[-1]; pre = g[(g.mi < 0) & (g.mi >= -60)]; w = lambda n: (lambda q: (q.close * q.volume).sum() / max(q.volume.sum(), 1) if len(q) and q.volume.sum() > 0 else np.nan)(r[r.mi < n]); o.append(dict(j=j, k=k, yh=float(col("O", j)[k]), lo=r.open.iloc[0] / c, m1=w(1) / c, m5=w(5) / c, m15=w(15) / c, pre=pre.close.iloc[-1] / c if len(pre) else np.nan, v5=(r[r.mi < 5].close * r[r.mi < 5].volume).sum(), rng=(r[r.mi < 1].high.max() / r[r.mi < 1].low.min() - 1) if (r.mi < 1).any() else np.nan))
o = pd.DataFrame(o); print("events with minutes", len(o), "rows", len(m)); print((100 * (o[["lo", "m1", "m5", "m15", "pre"]].div(o.yh, axis=0) - 1)).describe(percentiles=[.1, .25, .5, .75, .9]).round(2).to_string()); print("dollars traded in the first 5 minutes, quartiles", o.v5.quantile([.1, .25, .5, .75]).round(0).tolist(), "first-minute range %", (100 * o.rng).median().round(1))
print("short, opening to close, %:", {c: round(100 * (1 - 1 / o[c]).mean(), 2) for c in ("yh", "lo", "m1", "m5", "m15", "pre")})
