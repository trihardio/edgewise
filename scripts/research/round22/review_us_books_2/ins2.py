"""Claim 3, blind: the 12 settings in my simulator, bought at the opening or partly the evening before; the slot has its true size (a fifth or a tenth of $100,000) and the clock starts at the LAST Form 4 of the evening."""
from base import *; import duckdb, glob
c = duckdb.connect(); c.execute("set timezone='America/New_York'; set memory_limit='600MB'"); R = panel(); P = np.load(UF / "P.npy", mmap_mode="r"); a0, a1 = np.searchsorted(days, np.datetime64("2024-01-01")), np.searchsorted(days, np.datetime64("2026-04-01"))
x = pd.read_parquet(LAB / "data/ins.parquet"); x = x[x.ok].reset_index(drop=True); big = np.nanmax(x[["q3", "q5", "q10"]].values, 1); f = c.execute(f"select j, k, max(kd)::timestamp l, min(kd)::timestamp f, count(distinct acc) n from (select j, k, acc, max(kd) kd from '{UF}/ev.parquet' where k between {a0} and {a1} group by 1,2,3) where extract(hour from kd)>=16 group by 1,2").df(); FI = {(a, b): (l, q) for a, b, l, q in zip(f.j, f.k, f.l, f.f)}; allk = set(zip(*c.execute(f"select distinct j, k from '{UF}/ev.parquet' where k between {a0} and {a1}").df().values.T))
w = x[(x.i >= a0) & (x.i < a1) & (big >= .9)]; print("picks in the window", len(w), "with a Form 4 for that session", np.mean([(a, b) in allk for a, b in zip(w.j, w.i)]).round(2), "in the evening", np.mean([(a, b) in FI for a, b in zip(w.j, w.i)]).round(2))
G = {}; need_s = {str(YS[j]) for j in w.j if YS[j] != ""}; need_s |= {s.replace("-", ".") for s in need_s}
c.register("S", pd.DataFrame({"ticker": sorted(need_s)})); B = c.execute(f"select replace(ticker,'.','-') s, t, high, volume, close from read_parquet('{LAB}/data/ah/202[456]-*.parquet', union_by_name=true) join S using(ticker) where extract(hour from t)>=15 order by 1,2").df().drop_duplicates(["s", "t"]); G = {k: g for k, g in B.groupby("s")}
def eve(which, acct, n, delay=30, share=.2):
    q = x.eo.values.astype("f8").copy(); cnt = 0; fr = []; sv = []
    for r, j, e, eo in zip(w.index, w.j, w.i, w.eo):
        if (j, e) not in FI or not np.isfinite(eo): continue
        b = G.get(str(YS[j])); d = pd.Timestamp(days[e - 1]); ta = FI[(j, e)][0 if which == "last" else 1]
        if b is None or ta < d + pd.Timedelta(hours=16) or ta > d + pd.Timedelta(hours=20): continue
        t = b.t.values; reg = b[(t >= np.datetime64(d + pd.Timedelta(hours=15))) & (t < np.datetime64(d + pd.Timedelta(hours=16)))]
        if not len(reg): continue
        s = b[(t >= np.datetime64(ta + pd.Timedelta(minutes=delay))) & (t < np.datetime64(d + pd.Timedelta(hours=20)))]; slot = acct / n; usd = sh_ = 0.
        for h, v in zip(s.high.values, s.volume.values):
            m = min(slot - usd, share * v * h); usd += m; sh_ += m / h
            if usd >= slot - 1: break
        if usd <= 0: continue
        up = usd / sh_ / reg.close.iloc[-1]; nx = (1 + R[e, j]) * eo; fn = usd / slot                                       # evening price and next opening, both over the last close
        if up > 3 or up < .3: continue
        q[r] = eo * (fn * up + (1 - fn) * nx) / nx; cnt += 1; fr.append(fn); sv.append(nx / up - 1)
    print(f"  {which} filing, slot ${slot if len(fr) else 0:,.0f}: fills {cnt}, share filled {np.mean(fr):.2f}, opening over evening price {100 * np.mean(sv):+.2f}%"); return q
VI = [(h, p, n) for h in (3, 5, 10) for p in (.95, .90) for n in (5, 10)]
def bk(eos, cost=1.):
    o = []
    for h, p, n in VI:
        s = np.nan_to_num(x[f"q{h}"].values, nan=-1); k = np.flatnonzero(s >= p); k = k[np.lexsort((-s[k], x.i.values[k]))]; o.append(sim(R, x.i.values[k], x.j.values[k], eos[n][k], x.cM.values[k] * cost, h, n, s0=int(np.searchsorted(days, np.datetime64("2013-01-01"))))[0])
    return np.mean(o, 0)
eo = x.eo.values.astype("f8"); b0 = bk({5: eo, 10: eo}); K = dict(a="2024-01-01", e="2026-04-01"); m = (days >= np.datetime64("2024-01-01")) & (days < np.datetime64("2026-04-01")); fresh = (days >= np.datetime64("2024-01-01")) & (days < np.datetime64("2024-10-01")); show("today's fill, full history", b0, a="2013-01-01"); show("today's fill", b0, **K); b2 = bk({5: eo, 10: eo}, 2.); show("2x costs", b2, **K)
for nm, wh, acct, sl in (("as claimed: slot of a fifteenth, first filing", "first", 1e5, {5: 15, 10: 15}), ("first filing, true slots", "first", 1e5, {5: 5, 10: 10}), ("LAST filing, true slots", "last", 1e5, {5: 5, 10: 10}), ("last filing, true slots, $20,000", "last", 2e4, {5: 5, 10: 10})):
    q = {n: eve(wh, acct, v) for n, v in sl.items()}; r = bk(q); show(nm, r, **K); diff("gain", r, b0, m); diff("gain, nine fresh months", r, b0, fresh)
    if "LAST" in nm: pd.DataFrame(dict(date=days[m], ret=r[m])).to_csv(H_ / "returns_insider_evening_corrected.csv", index=False); r2 = bk(q, 2.); show("   2x costs", r2, **K); diff("gain at 2x costs", r2, b2, m)
