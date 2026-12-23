"""8-K events on the grid. data/k8.parquet: one row per 8-K of a panel company (j, k = first session that opens after the SEC accepted it, items, size, hour). data/fitem.npz: counts by item over 21/63/252 sessions,
late-evening and Friday filings, filings with many items."""
from grid import *
ITEMS = ["1.01", "1.02", "1.03", "1.05", "2.01", "2.02", "2.03", "2.04", "2.05", "2.06", "3.01", "3.02", "3.03", "4.01", "4.02", "5.01", "5.02", "5.03", "5.07", "7.01", "8.01"]
def build():
    c = duckdb.connect(); c.execute("set memory_limit='800MB'; set threads=2"); c.register("p", pd.DataFrame({"cik": ciks, "j": np.arange(N)}))
    e = c.execute(f"""select p.j, f.accession_no an, f.is_amendment am, f.knowledge_date kd, f.accepted_at_et et, f.filing_date fd, f.items_raw items, f.item_count ni from '{W}/k8/filings_part-*.parquet' f join p on lpad(f.cik,10,'0')=p.cik where f.knowledge_date>='2009-06-01'""").df()
    e["k"] = next_session(e.kd); e["et"] = pd.to_datetime(e.et); e = e.sort_values(["j", "k", "et"]).reset_index(drop=True); e.drop(columns=["kd"]).to_parquet(W / "k8.parquet"); return e
def counts(j, k, w=(21, 63, 252)):
    g = pd.read_parquet(W / "grid.parquet", columns=["t", "j"]); r = (g.t.values - G0) // STEP; o = []
    for W_ in w: M = np.zeros((len(GR) + 1, N), "f4"); a = np.searchsorted(GR, k); b = np.searchsorted(GR, k + W_); ok = a < len(GR); np.add.at(M, (a[ok], j[ok]), 1); ok &= b < len(GR); np.add.at(M, (b[ok], j[ok]), -1); o.append(np.cumsum(M, 0)[r, g.j.values])
    return np.column_stack(o)
if __name__ == "__main__":
    e = build(); print(len(e), e.fd.min(), e.fd.max(), e.groupby(pd.to_datetime(e.fd).dt.year).size().to_dict()); X, nm = [], []; it = e["items"].fillna("")
    hr = e.et.dt.hour * 60 + e.et.dt.minute
    S = {i: it.str.contains(i, regex=False) for i in ITEMS} | {"am": e.am.astype(bool), "late": hr >= 17 * 60, "fri": (e.et.dt.day_of_week == 4) & (hr >= 16 * 60), "many": e.ni >= 4, "alone8.01": it.isin(["8.01", "8.01,9.01"]), "alone5.02": it.isin(["5.02"]), "3.02&1.01": it.str.contains("3.02", regex=False) & it.str.contains("1.01", regex=False)}
    for n, m in S.items(): q = e[m.values]; X.append(counts(q.j.values, q.k.values)); nm += [f"i{n}_{w}" for w in (21, 63, 252)]
    X = np.column_stack(X).astype("f4"); np.savez(W / "fitem.npz", X=X, names=np.array(nm)); print(X.shape, dict(zip(nm[2::3], X.mean(0)[2::3].round(2))))
