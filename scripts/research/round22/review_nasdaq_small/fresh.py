"""Years the lab never looked at: earnings releases of 2005 to November 2009. Only companies still trading in December 2009 are in the table, so jumps are judged against the other releases of the same quarter and size."""
import duckdb; from lib import *
F = H.parents[1] / "round19/us_factory/data"; K8 = H.parents[1] / "round20/us_text/data/k8"; c = duckdb.connect(); c.execute("set memory_limit='600MB'; set threads=2")
z = np.load(F / "meta.npz"); ck, SRC, YS = z["ciks"], z["SRC"], z["YS"]; u = np.flatnonzero(SRC == 1); c.register("p", pd.DataFrame({"cik": ck[u], "j": u, "sym": YS[u].astype(str)}))
cal = c.execute(f"select distinct d from '{F}/yh.parquet' where sym='SPY' and d between '2005-01-01' and '2010-06-30' order by 1").df().d.values.astype("datetime64[D]")
q = c.execute(f"select p.j,p.cik,p.sym,f.accepted_at_et et from '{K8}/filings_part-*.parquet' f join p on lpad(f.cik,10,'0')=p.cik where f.items_raw like '%2.02%' and not f.is_amendment and f.filing_date::date between '2005-01-10' and '2009-11-30'").df()
et = pd.to_datetime(q.et); m = (et.dt.hour * 60 + et.dt.minute).values; d = et.values.astype("datetime64[D]"); q["k"] = np.where(m >= 570, np.searchsorted(cal, d, side="right"), np.searchsorted(cal, d)); q = q.drop_duplicates(["j", "k"])
sh = c.execute(f"""select cik, arg_min(s,f) s, min(f) f from (select substr(source_folder,4,10) cik, filed::date f, max(try_cast(val_dec as double)) s from '{F}/facts/EntityCommonStockSharesOutstanding.parquet' where unit='shares' and try_cast(val_dec as double)>1e5 group by 1,2) group by 1""").df().set_index("cik")
sp = c.execute(f"select symbol sym, report_date::date d, split_factor sf from '{F}/defeatbeta/data/US/stock_split_events.parquet'").df()
def fr(x): a = str(x).replace("/", ":").split(":"); return float(a[0]) / float(a[1]) if len(a) > 1 else float(a[0])
sp["a"] = sp.sf.map(fr); SP = {k: (x.d.values.astype("datetime64[D]"), x.a.values) for k, x in sp.groupby("sym")}
def bench(s):
    y = c.execute(f"select d,c from '{F}/yh.parquet' where sym='{s}' and d between '2005-01-01' and '2010-06-30' order by d").df().drop_duplicates("d"); return pd.Series(y.c.values, y.d.values.astype("datetime64[D]")).reindex(cal).ffill().values
iwm = bench("IWM"); rows = []; ns = sorted(q.sym.unique()); G = {k: v for k, v in q.groupby("sym")}
for a in range(0, len(ns), 500):
    c.register("w", pd.DataFrame({"sym": ns[a:a + 500]})); y = c.execute(f"select sym,d,c,v from '{F}/yh.parquet' join w using(sym) where d between '2005-01-01' and '2010-06-30' order by sym,d").df(); c.unregister("w")
    for s, x in y.groupby("sym"):
        g = G[s]; x = x.drop_duplicates("d"); p = np.full(len(cal), np.nan); v = p.copy(); i = np.searchsorted(cal, x.d.values.astype("datetime64[D]")); p[i] = x.c.values; v[i] = x.v.values; ci = g.cik.iloc[0]
        if ci not in sh.index: continue
        s0, f0 = sh.s[ci], np.datetime64(sh.f[ci], "D"); dd, aa = SP.get(s, (np.array([], "datetime64[D]"), np.array([])))
        adjsh = s0 * np.prod(aa[dd > f0])    # share count in today's split units, to go with Yahoo's split-adjusted closes
        for k in g.k.values:
            if k < 64 or k + 64 >= len(cal) or not np.isfinite(p[[k - 1, k, k + 1, k + 22, k + 43, k + 64]]).all(): continue
            raw = p[k - 1] * np.prod(aa[dd > cal[k]]); w = p[max(0, k - 252):k + 1]; lr = np.diff(np.log(p[k - 61:k])); dv = np.nanmean((p * v)[k - 20:k])
            if not raw >= 2 or np.nanstd(lr) < 1e-4: continue
            rows.append((g.j.iloc[0], k, adjsh * p[k - 1], raw, np.log(p[k] / p[k - 1]), np.nanstd(lr), p[k - 1] / p[k - 6] - 1, p[k - 1] / p[k - 22] - 1, p[k - 1] / p[k - 64] - 1, dv, p[k] * v[k], np.log(p[k] / np.nanmax(w)), *[p[k + 1 + h] / p[k + 1] - iwm[k + 1 + h] / iwm[k + 1] for h in (21, 42, 63)]))
e = pd.DataFrame(rows, columns="j k cap p0 jump sd60 r5 r21 r63 dv20 dvk hi52 x21 x42 x63".split()); e["day"] = cal[e.k]; e["qt"] = pd.PeriodIndex(e.day, freq="Q").astype(str); e.to_parquet(W / "fresh.parquet")
def t(x, d): x = np.clip(x, -1, 2); s = pd.Series(x - x.mean()).groupby(d).sum(); return 100 * x.mean(), x.mean() / (np.sqrt((s ** 2).sum()) / len(x)), len(x)
print("releases", len(e), "companies", e.j.nunique())
for lo, hi in ((4e7, 1.5e8), (1.5e8, 3e8), (3e8, 1e9), (1e9, 1e11)):
    b = e[(e.cap >= lo) & (e.cap < hi)]
    for h in (21, 42, 63):
        o = [];
        for jp in (.05, .08): m = b.jump > np.log(1 + jp); base = b[~m].groupby("qt")[f"x{h}"].mean(); x = (b[m][f"x{h}"].clip(-1, 2) - b[m].qt.map(base)).dropna(); o.append("jump>%d%%: %+.2f (t %.1f, n %d) raw %+.2f" % (100 * jp, *t(x.values, b.k[x.index].values), 100 * b[m][f"x{h}"].mean()))
        print(f"${lo / 1e6:.0f}-{hi / 1e6:.0f}m {h} sessions against other releases:", " | ".join(o))
b = e[(e.cap >= 4e7) & (e.cap < 3e8) & (e.jump > np.log(1.05))]; print("by year, 42 sessions, raw over IWM", (100 * b.groupby(pd.to_datetime(b.day).dt.year).x42.mean()).round(1).to_dict(), b.groupby(pd.to_datetime(b.day).dt.year).size().to_dict())
