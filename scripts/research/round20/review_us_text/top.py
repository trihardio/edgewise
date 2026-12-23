from book import *
J = z["J"]; inv = np.full(12842, -1); inv[J] = np.arange(len(J)); t = pd.read_parquet(HH / "lab_tr.parquet"); t["i"] = inv[t.j.values]; t = t[t.k >= Y0[2015]]
e = pd.read_parquet(HH / "ev.parquet"); sh = set(map(tuple, e[e.ty == "x5.06"][["i", "k"]].values)); shk = {}
for i, k in sh: shk.setdefault(i, []).append(k)
nm = duckdb.sql(f"select cik, any_value(company_name) n from read_parquet('{Path(__file__).parents[1]}/us_text/data/k8/*.parquet', union_by_name=true) group by 1").df().set_index("cik").n
t["cik"] = z["ciks"][t.i]; t["n"] = t.cik.map(nm).str[:24]; t["dt"] = days[t.k]; t["ret"] = t.net / t.w
worst = []; ds = []
for i, k, d in zip(t.i, t.k, t.days):
    x = R0[k:k + d, i].copy(); x[0] = 1 / O[k, i] - 1 if SRC[i] and np.isfinite(O[k, i]) else 0; worst.append((x.min(), int(x.argmin()))); ds.append(min((abs(k - q) for q in shk.get(i, []) if -5 <= k - q <= 260), default=9999))
t["fall"] = [w[0] for w in worst]; t["at"] = [w[1] for w in worst]; t["shell"] = ds; t["age"] = t.k - z["first"][t.i]; t["sdp"] = z["sd"][t.k - 1, t.i]; t.to_parquet(HH / "lab_tr2.parquet")
print("total", t.net.sum().round(3), "n", len(t)); print(t.sort_values("net", ascending=False).head(24)[["n", "dt", "src", "days", "w", "net", "ret", "fall", "at", "shell", "age"]].round(3).to_string())
print("after a 5.06 within a year:", (t.shell < 260).sum(), t[t.shell < 260].net.sum().round(3)); print(t[t.shell < 260].groupby("y").net.agg(["size", "sum"]).round(3).T.to_string())
print("falls > 25% in one day", (t.fall < -.25).sum(), t[t.fall < -.25].net.sum().round(3), "on days 0-3:", ((t.fall < -.15) & (t["at"] <= 3)).sum(), t[(t.fall < -.15) & (t["at"] <= 3)].net.sum().round(3))
