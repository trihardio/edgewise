"""Own rebuild of the Lock-up Fade. Raw files only: filing index, Form 4 tickers, Yahoo bars, fails-to-deliver closes, 10-Q cover share counts."""
import duckdb, numpy as np, pandas as pd, pickle, sys
from pathlib import Path
R = Path(__file__).parent; L = R.parent / "us_factory" / "data"; O = R / "data"
c = duckdb.connect(); c.execute("set memory_limit='1GB'; set threads=2")
iwm = c.execute(f"select d, c from '{L}/yh.parquet' where sym='IWM' and d>='2009-06-01' order by d").df().drop_duplicates("d")
days = iwm.d.values.astype("datetime64[D]"); T = len(days); iw = iwm.c.values.astype(float)
dv = c.execute(f"select report_date::date d, amount::double a from '{L}/defeatbeta/data/US/stock_dividend_events.parquet' where symbol='IWM'").df()
a = np.zeros(T); a[np.searchsorted(days, dv.d.values.astype("datetime64[D]")[dv.d.values.astype("datetime64[D]") >= days[0]]).clip(0, T-1)] = dv.a.values[dv.d.values.astype("datetime64[D]") >= days[0]]
hr = np.zeros(T); hr[1:] = (iw[1:] + a[1:]) / iw[:-1] - 1

def build():
    ipo = c.execute(f"select * from '{O}/ipo.parquet' order by d,cik").df()
    my = c.execute(f"select cik, tk from '{O}/m_yh.parquet'").df().groupby("cik").tk.apply(list)
    mf = c.execute(f"select cik, cusip, n from '{O}/m_ftd.parquet' order by n desc").df().drop_duplicates("cik").set_index("cik").cusip
    yh = {k: x for k, x in c.execute(f"select sym,d,c,v from '{O}/yh.parquet' order by d").df().groupby("sym")}
    fd = {k: x for k, x in c.execute(f"select cusip,s,p,sym from '{O}/ftd.parquet' order by s").df().groupby("cusip")}
    sh = {k: x for k, x in c.execute(f"""select substr(source_folder,4,10) cik, filed::date f, max(try_cast(val_dec as double)) sh from '{L}/facts/EntityCommonStockSharesOutstanding.parquet'
        where unit='shares' and try_cast(val_dec as double)>1e5 and substr(source_folder,4,10) in (select cik from '{O}/ipo.parquet') group by 1,2 order by 2""").df().groupby("cik")}
    sp = {k: x for k, x in c.execute(f"select symbol, report_date::date d, split_factor f from '{L}/defeatbeta/data/US/stock_split_events.parquet'").df().groupby("symbol")}
    def undo(tk, hi):                                              # Yahoo is split-adjusted: factor back to the price printed then
        x = sp.get(tk); k = 1.
        if x is not None:
            for q in x[x.d.values.astype("datetime64[D]") > days[hi - 1]].f: k *= float(q.split(":")[0]) / float(q.split(":")[1])
        return k
    out = []
    for r in ipo.itertuples():
        i0 = int(np.searchsorted(days, np.datetime64(r.d, "D"))); e = int(np.searchsorted(days, np.datetime64(r.d, "D") + 180))
        if e >= T: continue
        lo, hi = max(i0 - 2, 0), min(e + 8, T); W = days[lo:hi]; y = vol = f = None
        if r.cik in my.index:
            tkr = max(my[r.cik], key=lambda t_: (lambda q: ((q.d.values.astype("datetime64[D]") <= days[e])).sum())(yh[t_])); x = yh[tkr]; s = x.drop_duplicates("d").set_index(x.drop_duplicates("d").d.values.astype("datetime64[D]"))
            y = s.c.reindex(W).values.astype(float); vol = s.v.reindex(W).values.astype(float); y[~(y > 0)] = np.nan
        if r.cik in mf.index:
            x = fd[mf[r.cik]].drop_duplicates("s"); q = np.searchsorted(days, x.s.values.astype("datetime64[D]")) - 1   # price on the settlement row is the close one session earlier
            f = np.full(T, np.nan); ok = (q >= 0) & (q < T); f[q[ok]] = x.p.values[ok]; f = f[lo:hi]
        if y is not None and f is not None:
            b = np.isfinite(y) & np.isfinite(f); k = np.nanmedian(f[b] / y[b]) if b.sum() >= 5 else 1.; dis = np.nanmean(abs(f[b] / y[b] / k - 1) > .03) if b.sum() >= 5 else np.nan
            p = y * k if b.sum() >= 5 and dis < .2 else f; src = "Y" if p is not f else "F"
            if src == "Y": p = np.where(np.isfinite(p), p, f); dvv = y * vol
            else: dvv = np.full(len(W), np.nan)
        elif y is not None: p, src, dvv, dis = y * undo(tkr, hi), "y", y * vol, np.nan
        elif f is not None: p, src, dvv, dis = f, "F", np.full(len(W), np.nan), np.nan
        else: continue
        fin = np.flatnonzero(np.isfinite(p))
        if len(fin) < 20 or fin[0] + lo - i0 > 6: continue
        s = sh.get(r.cik); s = (s.f.values.astype("datetime64[D]"), s.sh.values) if s is not None else (np.array([], "datetime64[D]"), np.array([]))
        nm = fd[mf[r.cik]].sym.iloc[0] if r.cik in mf.index else my[r.cik][0]
        out.append(dict(cik=r.cik, tk=nm, d=r.d, s=r.s, e=e, lo=lo, first=int(fin[0] + lo), p=p, dv=dvv, src=src, dis=dis, sh=s))
    pickle.dump(out, open(O / "lock_own.pkl", "wb")); return out

if __name__ == "__main__":
    U = build(); print(len(U), pd.Series([u["src"] for u in U]).value_counts().to_dict(), pd.Series([u["dis"] for u in U]).describe().round(3).to_dict())
    print(pd.Series([u["d"].year for u in U]).value_counts().sort_index().to_dict())
