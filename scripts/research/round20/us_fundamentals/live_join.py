"""Live rows -> statement-source schema. Checks them against the source on the filings both have (July to September 2026), then writes data_live/wide/live.parquet with the filings the source does not have."""
from lib import *
import glob
f = sorted(glob.glob(str(ME / "data/live/*.parquet"))); c = duckdb.connect(); c.execute("set memory_limit='1200MB'; set threads=2"); src = str(ME / "data/wide/2*.parquet")
x = pd.concat([y for y in (pd.read_parquet(q) for q in f) if len(y)], ignore_index=True); print("companies", len(f), "rows", len(x), "filings", x.accession_number.nunique(), "since", x.filed_date.min(), "to", x.filed_date.max())
c.register("x", x); sch = c.execute(f"select column_name, column_type from (describe select * from read_parquet('{src}'))").fetchall(); con = [n for n, t in sch if t == "DOUBLE"]; have = [n for n in con if n in x.columns]
w = c.execute(f"select * from read_parquet('{src}') where filed_date>='2026-07-01' and (currency='USD' or currency is null) and accession_number in (select distinct accession_number from x)").df(); w["period_end"] = w.period_end.astype(str); z = x.merge(w, on=["accession_number", "period_end", "quarters"], suffixes=("", "_s")); print("rows on both sides", len(z), "filings in both", z.accession_number.nunique())
out = []
for n in have:
    a, b = z[n], z[n + "_s"]; h = a.notna() & b.notna(); out.append((n, int(b.notna().sum()), int((b.notna() & a.isna()).sum()), int((a.notna() & b.isna()).sum()), round(float((np.isclose(a[h], b[h], rtol=1e-4)).mean()) * 100, 1) if h.any() else None))
print("missing concepts", [n for n in con if n not in have]); print(pd.DataFrame(out, columns="concept source_has live_lacks source_lacks same_pct".split()).to_string(index=False))
L_ = ME / "data_live"; (L_ / "wide").mkdir(parents=True, exist_ok=True)
for q in [ME / "data/base.npz"] + [Path(g) for g in glob.glob(src)]:
    t = L_ / (q.name if q.name == "base.npz" else f"wide/{q.name}")
    if not t.exists(): t.symlink_to(q)
last = c.execute(f"select max(filed_date) from read_parquet('{src}')").fetchall()[0][0]; n = x[x.filed_date > str(last)[:10]].copy()
for k, t in sch:
    if k not in n.columns: n[k] = None
n["currency"] = "USD"; n["accepted_at"] = n.filed_date + " 17:00:00-05"; c.register("n", n); c.execute(f"copy (select {', '.join(f'cast("{k}" as {t}) "{k}"' for k, t in sch)} from n) to '{L_ / 'wide/zz_live.parquet'}' (format parquet)"); print("written", len(n), "rows,", n.accession_number.nunique(), "new filings from", n.cik.nunique(), "companies")
