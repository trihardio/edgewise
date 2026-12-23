"""US-listed foreign shares against their home listing (conversion restricted: Taiwan, India, Korea, Indonesia, Philippines).
Premium at the US close = ADR close / (home close of the same date x currency x ratio). Ratio drops out: only the deviation from its own mean is used."""
import duckdb, numpy as np, pandas as pd, pathlib
from cef import st, yrs
import yh
H = pathlib.Path(__file__).parent; D = H / "data"; U = H.parents[1] / "round19/us_factory/data"
PA = dict(TSM=("2330.TW", "TWD=X"), UMC=("2303.TW", "TWD=X"), ASX=("3711.TW", "TWD=X"), CHT=("2412.TW", "TWD=X"), INFY=("INFY.NS", "INR=X"), WIT=("WIPRO.NS", "INR=X"), HDB=("HDFCBANK.NS", "INR=X"), IBN=("ICICIBANK.NS", "INR=X"), RDY=("DRREDDY.NS", "INR=X"),
          KEP=("015760.KS", "KRW=X"), PKX=("005490.KS", "KRW=X"), SKM=("017670.KS", "KRW=X"), KB=("105560.KS", "KRW=X"), SHG=("055550.KS", "KRW=X"), WF=("316140.KS", "KRW=X"), KT=("030200.KS", "KRW=X"), LPL=("034220.KS", "KRW=X"), TLK=("TLKM.JK", None), PHI=("TEL.PS", "PHP=X"))
def fxclean(s):
    s = s.where(s > 0); m = s.rolling(11, center=False, min_periods=3).median(); return s.where((s / m - 1).abs() < .03).ffill(limit=5)
def load():
    y = duckdb.sql(f"select sym,d,h,l,c,v from '{U}/yh.parquet' where sym in ({','.join(repr(k) for k in PA)}) order by sym,d").df(); y["d"] = pd.to_datetime(y.d); y = y.drop_duplicates(["sym", "d"]); X = {k: y.pivot(index="d", columns="sym", values=k).astype("f8") for k in "hlcv"}
    dv = duckdb.sql(f"select symbol sym, report_date::date d, amount::double a from '{U}/defeatbeta/data/US/stock_dividend_events.parquet' where symbol in ({','.join(repr(k) for k in PA)})").df(); dv["d"] = pd.to_datetime(dv.d); ix = X["c"].index
    DV = dv.pivot_table(index="d", columns="sym", values="a", aggfunc="sum").reindex(ix).reindex(columns=X["c"].columns).fillna(0); Lo = {}; AD = {}
    for a, (h, f) in PA.items():
        q = yh.day(h)
        if q is None or a not in X["c"]: print("missing", a, h); continue
        c = q.close.where(q.close > 0); c = c.where(q.volume.fillna(0) > 0).reindex(ix.union(c.index)).ffill(limit=5).reindex(ix)
        if f: c = c / fxclean(yh.day(f).close).reindex(ix.union(yh.day(f).index)).ffill(limit=5).reindex(ix)
        Lo[a] = c
    return X, DV, pd.DataFrame(Lo)
if __name__ == "__main__":
    X, DV, Lo = load(); A = X["c"][Lo.columns]; L = np.log(A) - np.log(Lo); d = L.diff(); pd.to_pickle((X, DV, Lo), D / "adr.pkl")
    r = ((A + DV[A.columns]) / A.shift() - 1).clip(-.3, .3); ctry = {a: PA[a][1] or "IDR" for a in A}
    for a in A:
        q = L[a].dropna(); j = d[a].abs() > .25; dev = L[a] - L[a].rolling(20, min_periods=15).mean(); pe = [k for k in A if k != a]; x = r[a] - r[pe].mean(axis=1); f = x.rolling(5).sum().shift(-6)
        print(f"{a}: n{len(q)} from {q.index[0].year} breaks {int(j.sum())} dsd{100*d[a].std():.1f} dev20 sd {100*dev.std():.1f} corr next5d over the others {dev.corr(f):.3f} home next day {dev.corr(np.log(Lo[a]).diff().shift(-1)):.2f}")
