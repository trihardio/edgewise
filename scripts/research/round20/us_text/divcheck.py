"""Does the panel's daily return hold the dividends? Special dividends named in 8-Ks against the dividend table; and the big one-day falls inside the final book."""
from base import *
D_ = duckdb.sql(f"select symbol, report_date::date d, amount::double a from '{F}/defeatbeta/data/US/stock_dividend_events.parquet' where report_date>='2010-01-01'").df(); print("dividend rows by year", D_.groupby(pd.to_datetime(D_.d).dt.year).size().to_dict())
for s in ("KO", "T", "ELME", "COST", "XOM"): q = D_[D_.symbol == s]; print(s, len(q), q.sort_values("d").tail(3).values.tolist())
d = pd.read_parquet(W / "final_trades.parquet"); 
for x in d[d.day < -.35].itertuples():
    r = np.nan_to_num(np.array(R[x.k:x.k + x.days, x.j])); i = r.argmin(); p = np.array(P[x.k + i - 1:x.k + i + 2, x.j]); print(ciks[x.j], YS[x.j], days[x.k + i], "%.2f" % r[i], p.round(2), "src", x.src, "tot %.2f%%" % (100 * x.tot))
