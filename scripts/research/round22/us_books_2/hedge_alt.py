"""Other index shorts beside the same book: S&P 600, S&P 400, S&P 500, Nasdaq, half-half."""
from hedge import *
import duckdb
def ix(s):
    y=duckdb.sql(f"select d,c from '{O19}/yh.parquet' where sym='{s}' and d>='2009-11-25' order by d").df(); y["d"]=y.d.values.astype("datetime64[D]"); y=y.drop_duplicates("d").set_index("d").c; dv=duckdb.sql(f"select report_date::date d, amount::double a from '{O19}/defeatbeta/data/US/stock_dividend_events.parquet' where symbol='{s}'").df(); dv=pd.Series(dv.a.values,dv.d.values.astype("datetime64[D]")).groupby(level=0).sum(); return ((y+dv.reindex(y.index).fillna(0))/y.shift(1)-1).reindex(days).fillna(0).values
def alt(r,v,h0):
    rows=[]
    for s,fee in (("IJR",.0031),("MDY",.0056),("IWC",.0515),("IWN",.0059),("IWO",.0318),("SPY",.0032),("QQQ",.0037)):
        try: x=ix(s)
        except Exception as e: print(s,"no data",str(e)[:60]); continue
        if (x!=0).sum()<3000: print(s,"short history",(x!=0).sum()); continue
        h,C,B=hedge(r,v,idx=x,fee=fee); q=show(f"short {s} at its fee of today {100*fee:.2f}%",h); print("     v IWM measured:",dl(h,h0),"| always 100%:",round(stats(B[6])["cagr"],1),round(stats(B[6])["sh"],2)); rows.append(["hedge instrument",s,q["cagr"],q["sh"],""])
    trial(rows)
