"""US issuer (CIK, the panel's column) -> English Wikipedia titles, through Wikidata (CIK property, or ticker on NYSE/NASDAQ matched to the panel's symbol)."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np, pandas as pd, duckdb
ME = Path(__file__).parent; U = ME.parents[1] / "round19/us_factory/data"
z = np.load(U / "meta.npz", allow_pickle=True); ciks, LAST, YS = z["ciks"], z["LAST"], z["YS"].astype(str); col = {int(c): j for j, c in enumerate(ciks)}
a = pd.read_csv(ME / "data/wd_cik.csv", dtype=str); a["j"] = a.cik.str.extract(r"(\d+)")[0].astype(float).map(col)
b = pd.read_csv(ME / "data/wd_us.csv", dtype=str, keep_default_na=False)
tk = duckdb.sql(f"select cik, regexp_replace(tk,'[^A-Z]','','g') tk, max(b) b from '{U}/tk.parquet' group by 1,2").df(); tk["j"] = tk.cik.astype(float).map(col); tk = tk.dropna(subset=["j"])
amb = tk.groupby("tk").j.nunique(); ys = pd.Series(YS).str.replace(r"[^A-Z]", "", regex=True)
tk["same"] = ys.reindex(tk.j.astype(int)).values == tk.tk.values                                             # a ticker used by several issuers goes to its latest user, if that is the panel's own symbol
one = tk[(tk.tk.map(amb) == 1) | tk.same].sort_values(["same", "b"]).drop_duplicates("tk", keep="last").set_index("tk").j
b["j"] = b.t.str.upper().str.replace(r"[^A-Z]", "", regex=True).map(one)
print("by cik", a.j.notna().sum(), "by ticker", b.j.notna().sum())
m = pd.concat([a[["j", "title"]].assign(src="cik"), b[["j", "title"]].assign(src="tk")]).dropna().drop_duplicates(["j", "title"])
have = set(m.j[m.src == "cik"]); m = m[(m.src == "cik") | ~m.j.isin(have)]
dup = m.groupby("title").j.transform("nunique"); print("titles with two issuers", (dup > 1).sum())
m["dv"] = np.nan_to_num(np.array(np.load(U / "DV20.npy", mmap_mode="r")[:, m.j.astype(int)][-2500::50])).max(0); m = m.sort_values("dv").drop_duplicates("title", keep="last")
m = m.groupby("j").title.apply(lambda x: list(dict.fromkeys(x))[:3]).explode().reset_index(); m["j"] = m.j.astype(int); m["cik"] = ciks[m.j]; m["ys"] = YS[m.j]
dv = np.load(U / "DV20.npy", mmap_mode="r"); r = []
for y, i in ((2016, 1660), (2018, 2160), (2020, 2664), (2022, 3170), (2024, 3672), (2026, 4176)):
    v = np.nan_to_num(np.array(dv[i])); s = set(m.j); top = np.argsort(-v); f = lambda n: np.mean([k in s for k in top[:n]]); r.append((y, int((v > 5e6).sum()), round(f(200), 2), round(f(500), 2), round(f(1000), 2), round(f(2000), 2), round(np.mean([k in s for k in top[2000:4000]]), 2)))
print(pd.DataFrame(r, columns="y n5m top200 top500 top1000 top2000 r2000_4000".split()).to_string(index=False)); m.to_csv(ME / "data/map_us.csv", index=False); print(len(m), m.j.nunique())
v = np.nan_to_num(np.array(dv[4176])); top = np.argsort(-v)[:200]; print("missing big:", [YS[k] for k in top if k not in set(m.j)])
