"""Insider Scorecard bought in the evening, January 2024 to March 2026, with the dead in. The evening fill is review_us_books_2/ins2.py's (last Form 4 of the evening + 30 minutes, minute highs, a fifth of the volume, true slot of $100,000).
Dead companies have no after-hours minutes here unless their ticker is in the minute files: then they get the evening fill too, else the opening or first print. -> returns_insider_*_dead_in.csv"""
from ins_run import *; import glob
c = duckdb.connect(); c.execute("set timezone='America/New_York'; set memory_limit='600MB'"); a0, a1 = np.searchsorted(days, np.datetime64("2024-01-01")), np.searchsorted(days, np.datetime64("2026-04-01")); Ro = panel()
f = c.execute(f"select cik, max(kd)::timestamp l from (select cik, acc, max(kd) kd, any_value(kd) x from '{UF}/buys.parquet' group by 1,2) where extract(hour from kd)>=16 and kd>='2023-12-25' and kd<'2026-04-02' group by cik, kd::date").df(); f["j"] = f.cik.map({k: j for j, k in enumerate(ciks)}); f = f.dropna(subset=["j"]); f["k"] = np.searchsorted(days, f.l.values.astype("datetime64[D]"), side="right"); FI = {(int(a), int(b)): l for a, b, l in zip(f.j, f.k, f.l)}
t = pd.read_parquet(UF / "buys.parquet", columns=["cik", "tk", "kd"]); t = t[t.kd >= pd.Timestamp("2023-12-25", tz="UTC")].dropna(subset=["tk"]); t["s"] = t.tk.str.upper().str.replace(r"[^A-Z.\-]", "", regex=True).str.replace(".", "-", regex=False); TKJ = {k: g.mode().iloc[0] for k, g in t.groupby("cik").s if len(g.mode())}; name = lambda j: str(YS[j]) if YS[j] != "" else TKJ.get(ciks[j], "")
def eve(x, R, acct=1e5, delay=30, share=.2):
    big = x[["q3", "q5", "q10"]].max(axis=1); w = x[(x.i >= a0) & (x.i < a1) & (big >= .9)]; s = sorted({name(j) for j in w.j} - {""}); c.register("S", pd.DataFrame({"ticker": sorted(set(s) | {q.replace("-", ".") for q in s})})); B = c.execute(f"select replace(ticker,'.','-') s, t, high, volume, close from read_parquet('{LAB}/data/ah/202[456]-*.parquet', union_by_name=true) join S using(ticker) where extract(hour from t)>=15 order by 1,2").df().drop_duplicates(["s", "t"]); G = {k: g for k, g in B.groupby("s")}; o = {}
    for n in (5, 10):
        q = x.eo.values.astype("f8").copy(); cnt = [0, 0]; sv = []
        for r, j, e, eo, sr in zip(w.index, w.j, w.i, w.eo, w.src):
            b = G.get(name(j)); ta = FI.get((j, e))
            if ta is None or b is None: continue
            d = pd.Timestamp(days[e - 1])
            if ta < d + pd.Timedelta(hours=16) or ta > d + pd.Timedelta(hours=20): continue
            t = b.t.values; reg = b[(t >= np.datetime64(d + pd.Timedelta(hours=15))) & (t < np.datetime64(d + pd.Timedelta(hours=16)))]
            if not len(reg) or not np.isfinite(eo): continue
            u = b[(t >= np.datetime64(ta + pd.Timedelta(minutes=delay))) & (t < np.datetime64(d + pd.Timedelta(hours=20)))]; slot = acct / n; usd = sh_ = 0.
            for h, v in zip(u.high.values, u.volume.values):
                m = min(slot - usd, share * v * h); usd += m; sh_ += m / h
                if usd >= slot - 1: break
            if usd <= 0: continue
            up = usd / sh_ / reg.close.iloc[-1]; nx = (1 + R[e, j]) * eo; fn = usd / slot
            if up > 3 or up < .3: continue
            q[r] = eo * (fn * up + (1 - fn) * nx) / nx; cnt[int(sr == 0)] += 1; sv.append(nx / up - 1)
        o[n] = q; print(f"  slot ${slot:,.0f}: evening fills {cnt[0]} Yahoo names, {cnt[1]} SEC-priced; opening over evening price {100 * np.mean(sv):+.2f}%")
    return o
print("\n=== evening, January 2024 to March 2026"); r0 = bk(Ro, xl, eos=eve(xl, Ro)); show("as reviewed, evening", r0, **K24); r1 = bk(Ro, xo, eos=eve(xo, Ro)); show("my rebuild of the lab's table, evening", r1, **K24); Rn = paths("new"); r2 = bk(Rn, xn, eos=eve(xn, Rn)); show("dead in, evening", r2, **K24); show("dead in, evening, 2x costs", bk(Rn, xn, 2., eos=eve(xn, Rn)), **K24)
w2 = xn[(xn.i >= a0) & (xn.i < a1)]; print("events in the window", len(w2), "SEC-priced", (w2.src == 0).sum(), "dead", w2.dead.sum(), "| picks over .90", (w2[["q3", "q5", "q10"]].max(axis=1) >= .9).sum(), "of them dead", ((w2[["q3", "q5", "q10"]].max(axis=1) >= .9) & w2.dead).sum())
diff("evening less opening, dead in", r2, n1, m24); wr = lambda r, m, nm: pd.DataFrame(dict(date=days[m], ret=r[m])).to_csv(ME / nm, index=False); wr(n1, yr >= 2013, "returns_insider_paper_dead_in.csv"); wr(r2, m24, "returns_insider_evening_dead_in.csv"); np.savez(W / "ins_eve.npz", r0=r0, r1=r1, r2=r2)
