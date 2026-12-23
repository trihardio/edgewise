"""True parity: hide the source after 30 June 2026, read the July to September filings from data.sec.gov instead, and score them. Step 'make' writes data_par/wide, step 'cmp' compares."""
from lib import *
import glob
P_ = ME / "data_par"
if sys.argv[1] == "make":
    (P_ / "wide").mkdir(parents=True, exist_ok=True); t = P_ / "base.npz"; t.exists() or t.symlink_to(ME / "data/base.npz"); src = str(ME / "data/wide/2*.parquet"); c = duckdb.connect(); c.execute("set memory_limit='1200MB'; set threads=2")
    c.execute(f"copy (select * from read_parquet('{src}') where filed_date<='2026-06-30') to '{P_ / 'wide/a.parquet'}' (format parquet)"); sch = c.execute(f"select column_name, column_type from (describe select * from read_parquet('{src}'))").fetchall()
    n = pd.concat([y for y in (pd.read_parquet(q) for q in glob.glob(str(ME / "data/live/*.parquet"))) if len(y)], ignore_index=True); n = n[n.filed_date > "2026-06-30"].copy()
    for k, _ in sch:
        if k not in n.columns: n[k] = None
    n["currency"] = "USD"; n["accepted_at"] = n.filed_date + " 17:00:00-05"; c.register("n", n); c.execute(f"copy (select {', '.join(f'cast(\"{k}\" as {t}) \"{k}\"' for k, t in sch)} from n) to '{P_ / 'wide/zz_live.parquet'}' (format parquet)"); print("live rows", len(n))
else:
    A, B = np.load(ME / "data/evt2.npz"), np.load(P_ / "evt2.npz"); g0 = np.load(ME / "data/scores.npz")["grand"]; g1 = np.load(P_ / "live_grand.npy"); x = pd.DataFrame(dict(j=A["j"], a=A["a"], mc=A["mc"], g=g0)); x = x[(days[x.a] >= np.datetime64("2026-07-01")) & x.g.notna() & (x.mc >= 5e7) & (x.mc < 3e8)]; y = pd.DataFrame(dict(j=B["j"], a=B["a"], h=g1)); z = x.merge(y, on=["j", "a"]); z = z[z.h.notna()]
    print("band filings Jul-Sep in the backtest", len(x), "found live on the same day", len(z), "score corr", z.g.corr(z.h).round(4)); q = z.g > .98; print("backtest picks > 0.98", int(q.sum()), "live > 0.98", int((q & (z.h > .98)).sum()), "live > 0.95", int((q & (z.h > .95)).sum()), "live-only picks", int(((z.h > .98) & ~q).sum()))
