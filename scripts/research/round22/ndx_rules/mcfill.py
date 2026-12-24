"""Market value for companies whose filings give shares per class only (cover pages leave them out): share counts of the round 19 Yahoo copy, 45 days late, times its split-adjusted close.
 Exists only for companies listed today. -> data/mc2.npz (cols, MC2)"""
from panel import *
import duckdb
c = duckdb.connect(); c.execute("set memory_limit='600MB'; set threads=2"); F = U / "defeatbeta/data/US"; YS = z["YS"].astype(str)
need = [j for j in range(N) if YS[j] and YS[j] != "nan" and np.isfinite(np.asarray(P[ix("2012-01-03"):, j])).sum() > 60 and np.isnan(np.asarray(MC[ix("2012-01-03"):, j])[np.isfinite(np.asarray(P[ix("2012-01-03"):, j]))]).mean() > .2]
S = pd.DataFrame({"symbol": YS[need], "j": need}).drop_duplicates("symbol"); c.register("S", S); print("columns that lack a value", len(S))
s = c.execute(f"select j, report_date::date + 45 d, shares_outstanding::double v from '{F}/stock_shares_outstanding.parquet' join S using(symbol) order by 1,2").df(); p = c.execute(f"select j, report_date::date d, close::double c from '{F}/stock_prices.parquet' join S using(symbol) where report_date>='2011-06-01' order by 1,2").df()
p["d"] = pd.to_datetime(p.d); s["d"] = pd.to_datetime(s.d); G = dict(list(s.groupby("j"))); cols, out = [], []
for j, g in p.groupby("j"):
    if j not in G: continue
    a = G[j].drop_duplicates("d", keep="last"); k = np.searchsorted(a.d.values, g.d.values, side="right") - 1; m = np.where(k >= 0, a.v.values[np.maximum(k, 0)], np.nan) * g.c.values; r = np.full(T, np.nan, "f4"); i = pd.Index(days).get_indexer(g.d.values.astype("datetime64[D]")); r[i[i >= 0]] = m[i >= 0]; cols.append(j); out.append(r)
B = np.column_stack(out); J = np.array(cols); a = np.asarray(MC[:, J][::50], "f8"); q = np.log(B[::50] / a); print("filled", len(J), "where both exist: median gap %.3f, within 10%%: %.2f" % (np.nanmedian(q), np.nanmean(np.abs(q[np.isfinite(q)]) < .1))); np.savez(D / "mc2.npz", J=J, B=B)
for t in ("VIRT", "MC", "STEP", "GOOGL", "LBRT", "CARG"): j = col(t, "2023-06-01"); w = np.flatnonzero(J == j); print(t, round(float(B[ix("2023-06-01"), w[0]]) / 1e9, 2) if len(w) else "no", end=" | ")
