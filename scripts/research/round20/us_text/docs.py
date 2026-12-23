"""How much each 10-K and 10-Q changed against the company's own report a year earlier, from structure only (blocks of text, headings, items present): edgar-itemize files.
-> data/docs.parquet (one row per report) and data/fdoc.npz (latest known values on the grid, with their age)."""
from grid import *
def table():
    c = duckdb.connect(); c.execute("set memory_limit='900MB'; set threads=2"); c.register("p", pd.DataFrame({"cik": ciks, "j": np.arange(N)})); o = []
    for f in ("10k", "10q"):
        o.append(c.execute(f"""select p.j, d.an, a.fd, '{f}' f, d.nb, d.nn, d.nc, d.raw, d.it from (select replace(accession_number,'-','') an, any_value(lpad(cik::varchar,10,'0')) cik, sum(n_blocks) nb, sum(n_nodes) nn, sum(n_candidates) nc,
            sum(doc_raw_end-doc_raw_start) raw, any_value(array_to_string(list_sort(items_found),',')) it from '{W}/docs/documents-{f}.parquet' where filed_year>=2008 and doc_type not like '%/A' group by 1) d join p using(cik)
            join (select an, min(fd) fd from '{F}/cat.parquet' where form in ('10-K','10-Q','10-KT','10-QT','10-K405') group by 1) a using(an)""").df())
    d = pd.concat(o, ignore_index=True); d["fd"] = pd.to_datetime(d.fd); d = d.sort_values(["fd", "j"]).drop_duplicates(["j", "fd", "f"]).reset_index(drop=True); d["k"] = after_date(d.fd)
    p = d[["j", "f", "fd", "nb", "nn", "it", "raw"]].rename(columns={"nb": "nb0", "nn": "nn0", "it": "it0", "raw": "raw0"}); p["fp"] = p.fd; p["fd"] = p.fd + pd.Timedelta(days=365); p = p.sort_values("fd").reset_index(drop=True)
    d["fd"] = d.fd.astype("datetime64[ns]"); p["fd"] = p.fd.astype("datetime64[ns]"); m = pd.merge_asof(d, p, on="fd", by=["j", "f"], direction="nearest", tolerance=pd.Timedelta(days=60)); m = m[~(m.fp >= m.fd - pd.Timedelta(days=200))]
    m["db"] = np.log((m.nb + 20) / (m.nb0 + 20)); m["dn"] = np.log((m.nn + 5) / (m.nn0 + 5)); m["lb"] = np.log(m.nb + 20); m["late"] = (m.fd - m.fp).dt.days - 365
    S = [(set(str(a).split(",")), set(str(b).split(",")) if isinstance(b, str) else None) for a, b in zip(m.it, m.it0)]; m["new_it"] = [np.nan if b is None else len(a - b) for a, b in S]; m["gone_it"] = [np.nan if b is None else len(b - a) for a, b in S]
    m = m.drop(columns=["it0"]).reset_index(drop=True); m.to_parquet(W / "docs.parquet"); return m
if __name__ == "__main__":
    m = pd.read_parquet(W / "docs.parquet") if (W / "docs.parquet").exists() else table()
    g = pd.read_parquet(W / "grid.parquet", columns=["t", "j"]).astype("int64"); g["o"] = np.arange(len(g)); X, nm = [], []; C = ["db", "dn", "lb", "late", "new_it", "gone_it"]
    for f, lim in (("10k", 270), ("10q", 90)):
        q = m[m.f == f][["j", "k"] + C].sort_values("k").astype({"j": "int64", "k": "int64"}); q["k0"] = q.k; r = pd.merge_asof(g.sort_values("t"), q, left_on="t", right_on="k", by="j", tolerance=lim).sort_values("o"); X.append(r[C].values); X.append((r.t - r.k0).values[:, None]); X.append(np.abs(r[["db", "dn"]].values)); nm += [f"{f}_{c}" for c in C + ["age", "adb", "adn"]]
    X = np.column_stack(X).astype("f4"); np.savez(W / "fdoc.npz", X=X, names=np.array(nm)); print(dict(zip(nm, np.isfinite(X).mean(0).round(2))))
    # each report as an event
    for f in ("10k", "10q"):
        e = features(m[(m.f == f) & m.db.notna()][["j", "k"] + C]); e.to_parquet(W / f"e_doc_{f}.parquet"); e = e[(e.p >= 3) & (e.mc >= 3e8)]; e["qt"] = (e.k // 63); print(f, len(e))
        for c in ("db", "dn"):
            k = e.groupby("qt")[c].rank(pct=True); print("  ", c, " ".join("%d: %.2f(%.1f) %.2f(%.1f) |" % (i + 1, *[v for h in (21, 126) for v in (100 * tstat(e[f"g{h}"][(k > i / 5) & (k <= (i + 1) / 5)], e.k[(k > i / 5) & (k <= (i + 1) / 5)])[0], tstat(e[f"g{h}"][(k > i / 5) & (k <= (i + 1) / 5)], e.k[(k > i / 5) & (k <= (i + 1) / 5)])[1])]) for i in range(5)))
        for c in ("new_it", "gone_it"): print("  ", c, " ".join("%s: %.2f(%.1f) n%d |" % (l, 100 * tstat(e.g126[x], e.k[x])[0], tstat(e.g126[x], e.k[x])[1], x.sum()) for l, x in (("0", e[c] == 0), ("1", e[c] == 1), ("2+", e[c] >= 2))))
