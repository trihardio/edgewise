"""8-K item 3.01 filings by large companies (candidate exchange moves), and how many joiners/leavers the price tables hold."""
import duckdb, numpy as np, pandas as pd
from pathlib import Path
R = Path(__file__).resolve().parents[2]; U = R / "round19/us_factory/data"; D = Path(__file__).parent / "data"
c = duckdb.connect(); c.execute("set memory_limit='700MB'; set threads=2")
q = c.execute(f"select cik,form,acc,items,sic,an from '{U}/idx.parquet' where form like '8-K%' and items like '%3.01%'").df(); print("3.01 filings", len(q), q.acc.min(), q.acc.max())
z = np.load(U / "meta.npz"); days = z["days"]; ck = {k: j for j, k in enumerate(z["ciks"].astype(str))}; MC = np.load(U / "MC.npy", mmap_mode="r"); YS = z["YS"].astype(str)
q["j"] = q.cik.map(ck); q = q.dropna(subset=["j"]); q["j"] = q.j.astype(int); q["d"] = pd.to_datetime(q.acc.str[:19]); q["i"] = np.searchsorted(days, q.d.values.astype("datetime64[D]")) ; q = q[(q.i > 21) & (q.i < len(days))]
q["mc"] = [np.nanmax(MC[max(i - 21, 0):i, j]) if np.isfinite(MC[max(i - 21, 0):i, j]).any() else np.nan for i, j in zip(q.i, q.j)]; q["ys"] = YS[q.j]
big = q[q.mc > 2e9]; print("over 2bn", len(big), big.groupby(big.d.dt.year).size().to_dict()); big.to_parquet(D / "k301.parquet")
p = q[q["items"].str.contains("7.01|8.01") & (q.mc > 5e8)]; print("with 7.01/8.01 over 0.5bn", len(p)); q.to_parquet(D / "k301_all.parquet")
u = np.load(R / "round19/rescue_stocks/data/us.npz", allow_pickle=True); sy = set(u["sym"].astype(str))
ch = pd.read_csv(R / "round22/ndx_rotation/data/changes.csv", keep_default_na=False, parse_dates=["date"]); ch = ch[ch.date >= "2010-01-01"]
for s in ("add", "rem"): x = [t for t in ch[s] if t]; print(s, len(x), "in us.npz", sum(t in sy for t in x), "missing", [t for t in x if t not in sy][:60])
