"""First profit after a run of losses, read from the report itself; buy at Filing Drift's fill (first auction). Returns are minus IWM."""
from lib22 import *
z = np.load(W / "fd.npz"); an = pd.read_parquet(RS / "round21/filing_drift_2/data/times.parquet").an.values
c = duckdb.connect(); c.execute("set memory_limit='900MB'; set threads=2")
q = c.execute(f"""select lpad(cast(cik as varchar),10,'0') cik, accession_number an, period_end pe, max(quarters) q, any_value(net_income) ni, any_value(revenue) rev, any_value(operating_income) oi, min(accepted_at) t
 from read_parquet('{UF}/wide/*.parquet') where quarters=1 and form in ('10-Q','10-K','10-KT','10-QT') group by 1,2,3""").df(); q["pe"] = pd.to_datetime(q.pe)
q = q.sort_values(["an", "pe"]).groupby("an").tail(1).sort_values(["cik", "pe", "t"]).drop_duplicates(["cik", "pe"]); print(len(q), "net income known", q.ni.notna().mean().round(3))
q["loss"] = (q.ni <= 0).astype(float).where(q.ni.notna()); G = q.groupby("cik"); q["past"] = sum(G.loss.shift(i) for i in range(1, 5)); q["past8"] = sum(G.loss.shift(i) for i in range(1, 9)); q["r4"] = G.rev.shift(4); q["ni1"] = G.ni.shift(1); q["gap"] = (q.pe - G.pe.shift(4)).dt.days
q = q.set_index("an").reindex(an); k = z["a"].astype(int) + 1; ok = (z["px"] >= 2) & (z["hs"] < .015) & (q.gap.values < 400); y = yr[np.minimum(k, T - 1)]
S = {"first profit after 4 losses": (q.ni > 0) & (q.past == 4), "after 8 losses": (q.ni > 0) & (q.past8 == 8), "after 8, sales +20%": (q.ni > 0) & (q.past8 == 8) & (q.rev > 1.2 * q.r4), "after 4, sales +20%": (q.ni > 0) & (q.past == 4) & (q.rev > 1.2 * q.r4), "first loss after 4 profits": (q.ni <= 0) & (q.past == 0), "still losing": (q.ni <= 0) & (q.past == 4), "still earning": (q.ni > 0) & (q.past == 0)}
for b, lo, hi in (("15-50m", 1.5e7, 5e7), ("50-300m", 5e7, 3e8), ("300m-2bn", 3e8, 2e9)):
    for n, m in S.items():
        u = m.values & ok & (z["mc"] >= lo) & (z["mc"] < hi); r = [cm(z[f"y{h}"][u], np.minimum(k[u], T - 1)) for h in (10, 21, 42, 63)]; e2 = [cm(z["y63"][u & w], k[u & w])[0] for w in (y <= 2018, y > 2018)]
        print(f"{b:9s} {n:28s} n{r[1][2]:6d}", " ".join("%d:%.1f(%.1f)" % (h, 100 * x[0], x[1]) for h, x in zip((10, 21, 42, 63), r)), "| 63 to18 %.1f 19on %.1f" % (100 * e2[0], 100 * e2[1]), "score med %.2f" % np.nanmedian(z["g"][u]))
