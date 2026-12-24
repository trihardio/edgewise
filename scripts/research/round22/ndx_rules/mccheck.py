"""How good is the market-value panel? coverage by year, top names, foreign issuers"""
from panel import *
import duckdb
for y in (2011, 2015, 2019, 2023, 2026):
    i = ix(f"{y}-10-30") if y < 2026 else ix("2026-11-27"); m = np.asarray(MC[i], "f8"); p = np.asarray(P[i], "f8"); ok = np.isfinite(p); print(y, "priced", ok.sum(), "with value", (np.isfinite(m) & ok).sum(), "over 10bn", (m > 1e10).sum(), "top", [(z["YS"][j], round(m[j] / 1e9)) for j in np.argsort(-np.nan_to_num(m))[:14]])
c = duckdb.connect(); q = c.execute(f"select cik, any_value(sic) sic from '{U}/idx.parquet' where sic<>'' group by 1").df(); print("sic known", q.cik.isin(CK).sum()); q.to_parquet(D / "sic.parquet")
for t in ("ASML", "PDD", "JD", "BIDU", "NTES", "ARM", "AZN", "TCOM", "MELI", "NXPI", "LIN", "TRI", "SHOP", "FER", "CCEP", "ANT", "SPCX", "MDLN", "CRWV", "NBIS", "GOOGL", "WMT", "KMB"):
    j = col(t, "2026-11-30", 2000); print(t, j, None if j < 0 else (str(days[LAST[j]]), np.round(float(np.nan_to_num(MC[ix("2026-11-27"), j])) / 1e9, 1), float(np.nan_to_num(P[ix("2026-11-27"), j]))), end=" | ")
