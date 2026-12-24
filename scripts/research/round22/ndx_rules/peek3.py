from panel import *
import duckdb
c = duckdb.connect(); c.execute("set memory_limit='500MB'; set threads=2"); F = RS / "round20/us_text/data/k8.parquet"; print(c.execute(f"describe select * from '{F}'").df()[["column_name", "column_type"]].values.tolist())
d = c.execute(f"select * from '{F}' where items like '%3.01%'").df(); d["d"] = pd.to_datetime(d.fd).astype("datetime64[ns]"); d = d.dropna(subset=["j", "d"]); d["i"] = [ix(x) for x in d.d]; m2 = np.load(D / "mc2.npz"); J = {int(j): n for n, j in enumerate(m2["J"])}; B = m2["B"]
def mc(i, j): i = min(i, T - 1); a = float(MC[i, j]); return a if np.isfinite(a) else float(B[i, J[j]]) if j in J else np.nan
d["mc"] = [mc(i, int(j)) / 1e9 for i, j in zip(d.i, d.j)]; YS = z["YS"].astype(str); now = set(x.split("|")[0] for x in open(D / "nasdaqlisted.txt", encoding="utf-8")); d["t"] = YS[d.j.astype(int)]; g = d[(d.mc > 12) & (LAST[d.j.astype(int)] - d.i > 40) & (d.d > "2018-06-01")].sort_values("d"); print(" ".join(f"{str(r.d)[:10]}:{r.t}{'N' if r.t in now else ''}({r.mc:.0f})" for r in g.itertuples()))
