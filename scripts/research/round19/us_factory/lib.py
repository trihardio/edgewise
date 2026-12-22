"""Shared loader: the survivor-free panel, SPY/IWM/cash, point-in-time public float."""
import duckdb, numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).parent / "data"
z = np.load(D / "meta.npz"); days, ciks, LAST, SRC, END = (z[k] for k in ("days", "ciks", "LAST", "SRC", "END")); R, P, O, DV = (np.load(D / f"{k}.npy", mmap_mode="r") for k in ("R", "P", "O", "DV")); T, N = R.shape
yr = days.astype("datetime64[Y]").astype(int) + 1970
def etf(s):
    y = duckdb.sql(f"select d,c from '{D}/yh.parquet' where sym='{s}' and d>='2009-11-25' order by d").df(); y["d"] = y.d.values.astype("datetime64[D]"); y = y.drop_duplicates("d").set_index("d").c
    dv = duckdb.sql(f"select report_date::date d, amount::double a from '{D}/defeatbeta/data/US/stock_dividend_events.parquet' where symbol='{s}'").df(); dv = pd.Series(dv.a.values, dv.d.values.astype("datetime64[D]"))
    r = (y + dv.reindex(y.index).fillna(0)) / y.shift(1) - 1; return r.reindex(days).fillna(0).values
def terminal(R, loss=-.5):
    """an unexplained last print (no sign of a deal) books this loss the day after"""
    R = np.array(R, order="F"); j = np.flatnonzero((END == 2) & (LAST < T - 1)); R[LAST[j] + 1, j] = loss; return R
def pit_shares():
    """cik -> (day index known, shares outstanding) from every 10-K/10-Q cover, by filing date"""
    f = duckdb.sql(f"""select substr(source_folder,4,10) cik, filed::date f, max(try_cast(val_dec as double)) sh from '{D}/facts/EntityCommonStockSharesOutstanding.parquet'
     where unit='shares' and try_cast(val_dec as double)>1e5 and date_diff('day',"end"::date,filed::date)<200 group by 1,2 order by 1,2""").df()
    f["i"] = np.searchsorted(days, f.f.values.astype("datetime64[D]"), side="right"); return {k: (x.i.values, x.sh.values) for k, x in f.groupby("cik")}
