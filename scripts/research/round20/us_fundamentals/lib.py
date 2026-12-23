"""Paths and the survivor-free US price panel of round 19 (us_factory), read-only."""
import sys; sys.dont_write_bytecode = True
import os, duckdb, numpy as np, pandas as pd
from pathlib import Path
ME = Path(__file__).parent; D = Path(os.environ.get("USF_D", ME / "data")); O19 = ME.parents[1] / "round19/us_factory/data"
z = np.load(O19 / "meta.npz"); days, ciks, LAST, SRC, END, YS = (z[k] for k in ("days", "ciks", "LAST", "SRC", "END", "YS")); T, N = len(days), len(ciks)
arr = lambda k: np.load(O19 / f"{k}.npy", mmap_mode="r")
yr = days.astype("datetime64[Y]").astype(int) + 1970; mo = days.astype("datetime64[M]").astype(int)
ME_IX = np.flatnonzero(np.r_[mo[1:] != mo[:-1], True])          # last session of each month (the last one is an unfinished month)
def etf(s):
    y = duckdb.sql(f"select d,c from '{O19}/yh.parquet' where sym='{s}' and d>='2009-11-25' order by d").df(); y["d"] = y.d.values.astype("datetime64[D]"); y = y.drop_duplicates("d").set_index("d").c
    dv = duckdb.sql(f"select report_date::date d, amount::double a from '{O19}/defeatbeta/data/US/stock_dividend_events.parquet' where symbol='{s}'").df(); dv = pd.Series(dv.a.values, dv.d.values.astype("datetime64[D]"))
    return ((y + dv.reindex(y.index).fillna(0)) / y.shift(1) - 1).reindex(days).fillna(0).values
