"""Labels of the figures the parser misses: the report's number is in the release text, but no item was read. miss.py <item> ..."""
from rows import *
import collections
d = pd.read_parquet(DD / "pr_rows.parquet"); d = d[d.mc < 3e8]; T_ = {}
for an, t, s in texts():
    if "PR" + an in set(d.accession_number[:0]): pass
    T_[an] = t if s == "ex" else ""
    if len(T_) > 6000: break
c = duckdb.connect(); c.execute("set memory_limit='700MB'; set threads=2"); d["period_end"] = pd.to_datetime(d.period_end); c.register("d", d[["cik", "period_end", "quarters"]].drop_duplicates())
for k in sys.argv[1:]:
    w = c.execute(f"select cik,period_end,quarters,arg_min({k},w.accepted_at) v from read_parquet('{UF}/data/wide/*.parquet') w join d using(cik,period_end,quarters) where {k} is not null group by all").df(); w["period_end"] = pd.to_datetime(w.period_end).astype("datetime64[s]"); d["period_end"] = d.period_end.astype("datetime64[s]"); m = d[d[k].isna()].merge(w, on=["cik", "period_end", "quarters"]); n = collections.Counter(); z = 0
    for an, v in zip(m.accession_number, m.v):
        t = T_.get(an[2:], ""); f = [f"{abs(v) / s:,.0f}" for s in (1e3, 1)]; h = next((l for l in t.split("\n") if "|" in l and any(q in l for q in f if len(q) > 3)), None)
        if h: n[h.split("|")[0].strip().lower()[:70]] += 1
        else: z += 1
    print(k, "missed", len(m), "not in the text", z, n.most_common(16))
