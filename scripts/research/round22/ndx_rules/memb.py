"""S&P 500/400/600 membership per panel column and day, rebuilt backwards from the list of 23 Dec 2026 and the change tables; plus GAAP profit as filed.
 -> data/memb.npy (int16 0 none, else 500/400/600; 600 is only known from 2019 on), data/prof.parquet (cik, first session known, TTM and last-quarter net income)"""
from panel import *
import duckdb
S = RS / "round20/wildcard/data/sp"; v = pd.read_parquet(D / "sp_events.parquet"); M = np.zeros((T, N), "int16")
for i in ("500", "400", "600"):
    t = (S / f"s{i}.txt").read_text(encoding="utf-8"); t = t[t.index('id="constituents"'):]; t = t[:t.index("\n|}")]
    base = pd.Timestamp("2026-05-10" if i == "500" else "2026-12-03"); now = [re.sub(r"[^A-Z]", "", x.upper()) for x in re.findall(r"\{\{(?:Nyse|Nasdaq|NYSE|NASDAQ|Cboe|BZX|Amex)\w*[^|}]*\|([^}|]*)", t)]
    e = v[v.ix == i].sort_values("eff", ascending=False); cur = {}; miss = []
    for k in now:
        j = col(k, "2026-12-20", 400)
        if j < 0: miss.append(k)
        else: cur[j] = T
    odd = 0; later, e = e[e.eff > base], e[e.eff <= base]      # the saved S&P 500 page is of May 2026
    for d, g in e.groupby("eff", sort=False):
        c = ix(d)
        for r in g[g.side == "add"].itertuples():
            j = col(r.t, d)
            if j in cur: M[c:cur.pop(j), j] = int(i)
            elif j >= 0: odd += 1
        for r in g[g.side == "rem"].itertuples():
            j = col(r.t, d - pd.Timedelta(days=3))
            if j >= 0 and j not in cur: cur[j] = c
    first = ix(v[v.ix == i].eff.min()); s0 = 0 if i != "600" else ix("2019-01-02")
    for j, b in cur.items(): M[s0:b, j] = int(i)
    for r in later.sort_values(["eff", "side"], ascending=[True, False]).itertuples():
        j, c = col(r.t, r.eff - pd.Timedelta(days=2)), ix(r.eff)
        if j >= 0: M[c:, j] = int(i) if r.side == "add" else np.where(M[c:, j] == int(i), 0, M[c:, j])
    print(i, "now", len(now), "not mapped", miss[:12], "joiners not found in the later list", odd, "members by year", {int(y): int((M[ix(f"{y}-06-30") if y < 2026 else T - 1] == int(i)).sum()) for y in range(2010, 2027)})
np.save(D / "memb.npy", M)
c = duckdb.connect(); c.execute("set memory_limit='700MB'; set threads=2")
q = c.execute(f"""select lpad(cast(cik as varchar),10,'0') cik, accession_number an, form, period_end::date pe, quarters q, any_value(net_income)::double ni, min(accepted_at) acc, min(filed_date::date) fd
 from '{RS}/round20/us_fundamentals/data/wide/*.parquet' where quarters in (1,2,3,4) and form in ('10-Q','10-K','10-KT','10-QT') and net_income is not null group by 1,2,3,4,5""").df(); q["pe"] = pd.to_datetime(q.pe); q["fd"] = pd.to_datetime(q.fd); q = q[q.cik.isin(CK)]
out = []
for k, g in q.groupby("cik"):
    seen = {}      # (period end, quarters) -> value as last filed
    for an, f in g.sort_values("fd").groupby("an", sort=False):
        for r in f.itertuples(): seen[(r.pe, r.q)] = r.ni
        e = f.pe.max(); w = f[f.pe == e]; qs = sorted(w.q); near = lambda n, m: next((seen[x] for x in seen if x[1] == m and abs((e - pd.DateOffset(months=3 * n) - x[0]).days) <= 12), np.nan)
        last = seen.get((e, 1), np.nan); y = max(qs)
        if last != last and y > 1: last = seen[(e, y)] - near(1, y - 1)
        ttm = seen[(e, 4)] if y == 4 else (near(y, 4) + seen[(e, y)] - near(4, y))
        if ttm != ttm: ttm = sum(near(n, 1) for n in range(1, 4)) + last
        out.append((k, f.fd.min(), e, last, ttm))
p = pd.DataFrame(out, columns=["cik", "fd", "pe", "q1", "ttm"]); p = p[(p.fd - p.pe).dt.days < 200]; p["i"] = [ix(d) for d in p.fd]; p.to_parquet(D / "prof.parquet")
print(len(p), "filings,", p.cik.nunique(), "companies, last quarter known", p.q1.notna().mean().round(3), "ttm known", p.ttm.notna().mean().round(3)); print(p.groupby(p.fd.dt.year)[["q1", "ttm"]].agg(["count"]).T.to_string())
