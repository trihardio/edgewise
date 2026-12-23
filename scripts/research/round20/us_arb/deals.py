"""Announced deals from EDGAR form types + the dead-stock panel (round 19 us_factory). Events -> data/deals.parquet
A deal is known when the target files a merger form (DEFM14A PREM14A SC 14D9 SC TO-T DEFM14C) or an 8-K 1.01 with DEFA14A/425/SC TO-C within two days."""
import duckdb, numpy as np, pandas as pd, pathlib
H = pathlib.Path(__file__).parent; D = H / "data"; U = H.parents[1] / "round19/us_factory/data"
z = np.load(U / "meta.npz"); days, ciks, LAST, SRC, END = (z[k] for k in ("days", "ciks", "LAST", "SRC", "END")); T, N = len(days), len(ciks)
R, P, DV = (np.load(U / f"{k}.npy", mmap_mode="r") for k in ("R", "P", "DV")); col = {k: j for j, k in enumerate(ciks)}
if __name__ == "__main__":
    c = duckdb.connect(); c.execute("set memory_limit='900MB'; set threads=2")
    f = c.execute(f"""select cik, form, fd, min(acc) acc from '{U}/idx.parquet' where form in ('DEFM14A','PREM14A','SC 14D9','SC TO-T','DEFM14C','DEFA14A','425','SC TO-C','SC 13E3','S-4','25-NSE','15-12B','15-12G')
      or (form='8-K' and (items like '%1.01%' or items like '%1.02%')) group by 1,2,3""").df()
    f2 = c.execute(f"select cik, form, fd, null acc from '{U}/cat.parquet' where form in ('DEFM14A','PREM14A','SC 14D9','SC TO-T','DEFM14C','DEFA14A','425','SC TO-C','SC 13E3','S-4','25-NSE') and fd>'2025-02-14'").df()
    it = c.execute(f"select cik, fd, string_agg(items, ',') items from '{U}/idx.parquet' where form='8-K' and (items like '%1.01%' or items like '%1.02%') group by 1,2").df()
    f = pd.concat([f, f2]).drop_duplicates(["cik", "form", "fd"]); f = f[f.cik.isin(col)]; f["i"] = np.searchsorted(days, pd.to_datetime(f.fd).values.astype("datetime64[D]")); f["j"] = f.cik.map(col)
    it["i"] = np.searchsorted(days, pd.to_datetime(it.fd).values.astype("datetime64[D]")); it = it[it.cik.isin(col)]; it["j"] = it.cik.map(col); f.to_parquet(D / "forms.parquet"); it.to_parquet(D / "items.parquet")
    print(f.form.value_counts().to_dict()); print("8-K", len(it), it.fd.max())
