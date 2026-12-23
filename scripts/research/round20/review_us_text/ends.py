from book import *
i = np.flatnonzero((z["END"] == 2) & (LAST < T - 1)); lp = z["Pf"][LAST[i], i]; mc = z["MC"][LAST[i], i]; r = np.array([np.prod(1 + R0[max(0, LAST[j] - 20):LAST[j] + 1, j]) - 1 for j in i]); L = Path(__file__).parents[1] / "us_text/data/k8.parquet"
J = z["J"]; ev = pd.read_parquet(HH / "ev.parquet"); m = pd.read_parquet(HH / "meas2.parquet"); m = m[(z["END"][m.i] == 2) & (m["last"] < T - 1) & (m["last"] + 1 < m.k + 63)]; j = m.i.unique(); k8 = duckdb.sql(f"select j,et::date d,items from '{L}'").df(); k8 = k8[k8.j.isin(J[j])]; k8["k"] = np.searchsorted(days, k8.d.values.astype("datetime64[D]")); near = {}
for a, k, s in zip(k8.j, k8.k, k8["items"]): near.setdefault(a, []).append((k, s))
def why(a):
    s = ",".join(x for k, x in near.get(J[a], []) if x and LAST[a] - 15 <= k <= LAST[a] + 15); return "bankruptcy" if "1.03" in s else "deal closed (2.01, 5.01, 3.01 or 3.03)" if any(q in s for q in ("2.01", "5.01", "3.03", "3.01")) else "nothing said"
w = pd.Series([why(a) for a in j]); print("companies", len(j)); print(w.value_counts().to_string()); lpj = z["Pf"][LAST[j], j]; print("last price median", np.median(lpj).round(2), "under $1:", (lpj < 1).sum())
nm = duckdb.sql(f"select cik, any_value(company_name) n from read_parquet('{L.parent}/k8/*.parquet', union_by_name=true) group by 1").df().set_index("cik").n; q = [a for a, b in zip(j, w) if b.startswith("deal")][:14]; print([(str(nm.get(z["ciks"][a]))[:22], str(days[LAST[a]]), round(float(z["Pf"][LAST[a], a]), 1)) for a in q])
