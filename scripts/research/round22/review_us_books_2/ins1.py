"""Claim 3, blind: for the Insider Scorecard's own trades, what the evening purchase saves against the next opening. Raw Form 4 acceptance times, raw after-hours minutes."""
from base import *; import duckdb, glob
c = duckdb.connect(); c.execute("set timezone='America/New_York'; set memory_limit='600MB'")
t = pd.read_csv(UF / "scorecard_trades.csv"); a0, a1 = np.searchsorted(days, np.datetime64("2024-01-01")), np.searchsorted(days, np.datetime64("2026-04-01")); t = t[(t.ent >= a0) & (t.ent < a1)].reset_index(drop=True); O, P = (np.load(UF / f"{x}.npy", mmap_mode="r") for x in ("O", "P")); print("trades of the plain version", len(t), "hold sessions", (t.ex - t.ent).median())
f = c.execute(f"select j, k, acc, max(kd)::timestamp kd from '{UF}/ev.parquet' where k between {a0} and {a1} group by 1,2,3").df()
hs = pd.read_parquet(LAB / "data/ins.parquet", columns=["j", "i", "hs"]).drop_duplicates(["j", "i"]) ; out = []
for m in sorted(glob.glob(str(LAB / "data/ah/202[456]-*.parquet"))):
    mo = np.datetime64(m[-15:-8]); w = t[(days[t.ent].astype("datetime64[M]") == mo) | (days[t.ent - 1].astype("datetime64[M]") == mo)]; s = sorted({str(YS[j]).replace("-", ".") for j in w.j if YS[j] != ""} | {str(YS[j]) for j in w.j if YS[j] != ""})
    if len(s): x = c.execute(f"select ticker s, t, high, close, volume from '{m}' where ticker in ({','.join(repr(q) for q in s)}) order by s, t").df(); out.append(x)
B = pd.concat(out).drop_duplicates(["s", "t"]).sort_values(["s", "t"]); B["s"] = B.s.str.replace(".", "-", regex=False); G = {k: g for k, g in B.groupby("s")}; rows = []
for e, j in zip(t.ent, t.j):
    g = f[(f.j == j) & (f.k == e)]; pd_ = pd.Timestamp(days[e - 1]); ev = g[(g.kd >= pd_ + pd.Timedelta(hours=16)) & (g.kd < pd_ + pd.Timedelta(hours=22, minutes=5))]; r = dict(j=j, ent=e, n=len(g), nev=len(ev), eo=O[e, j], hit=False); b = G.get(str(YS[j])) if len(ev) else None
    if b is not None:
        d = pd.Timestamp(days[e]); cl = b[(b.t >= pd_ + pd.Timedelta(hours=15, minutes=30)) & (b.t < pd_ + pd.Timedelta(hours=16))]; op = b[(b.t >= d + pd.Timedelta(minutes=570)) & (b.t < d + pd.Timedelta(minutes=580))]; r["bars"] = len(cl) > 0
        r["o1"] = op.close.iloc[0] if len(op) else np.nan
        for nm, ta in (("last", ev.kd.max()), ("first", ev.kd.min())):
            q = b[(b.t >= ta + pd.Timedelta(minutes=30)) & (b.t < pd_ + pd.Timedelta(hours=20))]; need = 1e5 / 15; sh, usd = 0., 0.
            for h, v in zip(q.high, q.volume):
                x = min(need - usd, .2 * v * h); usd += x; sh += x / h
                if usd >= need - 1: break
            r["f_" + nm] = usd / need; r["p_" + nm] = usd / sh if sh else np.nan
        r["gap"] = (1 + (P[e, j] / P[e - 1, j] - 1)) * O[e, j] - 1 if np.isfinite(O[e, j]) else np.nan; r["lc"] = cl.close.iloc[-1] if len(cl) else np.nan
    rows.append(r)
r = pd.DataFrame(rows); print("found a filing for the entry day", (r.n > 0).mean().round(2), "in the evening", (r.nev > 0).mean().round(2), "with bars", (r.bars == True).mean().round(2))
yrs = (a1 - a0) / 252
for nm in ("last", "first"):
    op = r.lc * (1 + r.gap); sv = op / r["p_" + nm] - 1; ok = sv.notna() & (r["f_" + nm] > 0); y = sv[ok].clip(-.5, .5); g = (y * r["f_" + nm][ok] / 15); print(f"from the {nm} filing of the evening: fills {ok.sum()} of {len(r)}, share of slot {r['f_' + nm][ok].mean():.2f}, next opening over my evening price {100 * y.mean():+.2f}% (median {100 * y.median():+.2f}, t {y.mean() / y.std() * len(y) ** .5:.1f}), weighted {100 * (y * r['f_' + nm][ok]).sum() / r['f_' + nm][ok].sum():+.2f}% | adds {100 * g.sum() / yrs:+.1f} points a year on 15 slots, t {g.mean() / g.std() * len(g) ** .5:.1f}; without the 5 best {100 * (g.sum() - g.nlargest(5).sum()) / yrs:+.1f}")
    o2 = (r.o1 / r["p_" + nm] - 1)[ok]; print("    against the first minute's close in the same minute data", (100 * o2.mean()).round(2), "n", o2.notna().sum())
r.to_parquet(H_ / "data/ins1.parquet"); w = (days >= days[a0]) & (days < np.datetime64("2026-04-01"))
for nm, x in [("SPY", spy), ("IWM", iwm)] + [(f_, pd.read_csv(LAB / f"returns_{f_}.csv").pipe(lambda d: pd.Series(d.iloc[:, 1].values, pd.to_datetime(d.iloc[:, 0]))).reindex(pd.to_datetime(days)).fillna(0).values) for f_ in ("insider_evening_2024_2026", "insider_today_2024_2026")]: show(nm + " Jan 2024 to Mar 2026", x, a="2024-01-01", e="2026-04-01")
