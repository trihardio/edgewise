from panel import *
import duckdb
q = np.load(H.parent / "ndx_rotation/data/ndx.npz", allow_pickle=True); print({k: q[k].shape for k in q.files}, q["days"][[0, -1]], q["key"][:12])
c = duckdb.connect(); c.execute("set memory_limit='500MB'; set threads=2"); f = c.execute(f"select cik, form, fd::date d from '{U}/idx.parquet' where form in ('CERTNAS','CERTNYS','CERTARCA','CERTPAC','CERTBATS','CERTAMX')").df(); print(f.groupby([pd.to_datetime(f.d).dt.year, "form"]).size().unstack().to_string())
f["j"] = f.cik.map(CK); f = f.dropna(); f.to_parquet(D / "cert.parquet")
for t in "HON KDP PLTR SHOP WMT LIN AEP EXC TRI KMB GM HLT TSLA ABNB CRWD PEP WBD GEHC KHC MDLN CRWV SNDK AZN ARM".split():
    j = col(t, "2026-09-30", 1500); g = f[f.j == j].sort_values("d"); g = g[g.form.isin(["CERTNAS", "CERTNYS"])]; print(t, " ".join(f"{str(r.d)[:10]}{r.form[4:]}" for r in g.itertuples())[-90:], end=" | ")
