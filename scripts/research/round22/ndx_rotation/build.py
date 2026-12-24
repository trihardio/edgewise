"""One column per company that was in the Nasdaq-100 at any time since 2010. -> data/ndx.npz: days, key, name, R (total return), P (printed price), O (open/close, nan if none), DV, M (member that evening), j (issuer in round 19's panel, -1 if none), qqq, spy, bil"""
import duckdb, numpy as np, pandas as pd, sys
from walk import D
O19 = D.parents[2] / "round19/us_factory/data"; z = np.load(O19 / "meta.npz"); days = z["days"]; T = len(days); ck = z["ciks"].astype(str); YS = z["YS"].astype(str)
YH = {k: k for k in "ASML BIDU CCEP CHKP FER INFY JD NTES NXPI QGEN SHOP TCOM TEVA TRI VOD".split()} | {"CTRP": "TCOM", "RIMM": "BB"}
FT = dict(VIAB="92553P201", SHPG="82481R106", GOLD="752344309", MICC="L6388F110", VIP="92719A106"); SAME = {"LBTYK": "LBTYA", "LILAK": "LBTYA", "LILA": "LBTYA", "LMCK": "LMCA", "BATRA": "LMCA", "BATRK": "LMCA", "GOOG": "GOOGL", "FOX": "FOXA"}   # second share classes and trackers: the parent is already there
arr = lambda k: np.load(O19 / f"{k}.npy", mmap_mode="r")
c = duckdb.connect(); c.execute("set memory_limit='1200MB'; set threads=2"); ix = lambda d: np.searchsorted(days, np.datetime64(d, "D"))
def yh(s):
    y = c.execute(f"select d,o,c,v from '{O19}/yh.parquet' where sym='{s}' and d>='2009-11-25' order by d").df(); y["d"] = y.d.values.astype("datetime64[D]"); y = y.drop_duplicates("d").set_index("d").reindex(days)
    dv = c.execute(f"select report_date::date d, amount::double a from '{O19}/defeatbeta/data/US/stock_dividend_events.parquet' where symbol='{s}'").df(); dv = pd.Series(dv.a.values, dv.d.values.astype("datetime64[D]")).groupby(level=0).sum()
    p = y.c.ffill(); r = ((y.c + dv.reindex(days).fillna(0)) / p.shift(1) - 1); return r.fillna(0).values, y.c.values, (y.o / y.c).values, (y.c * y.v).values
def ftd(cu):
    f = c.execute(f"select s,median(p) p from '{O19}/ftd.parquet' where cusip='{cu}' group by 1 order by 1").df(); i = np.searchsorted(days, f.s.values.astype("datetime64[D]")) - 1; p = np.full(T, np.nan); ok = (i >= 0) & (i < T); p[i[ok]] = f.p.values[ok]
    s = pd.Series(p); r = (s / s.ffill().shift(1) - 1).fillna(0).values; return r, p, np.full(T, np.nan), np.full(T, np.nan)
def second():
    """Yahoo's own adjusted closes (round 19, rescue_stocks): cleaner than the panel's returns for LRCX, CTAS, MNST, LBTYA (dividends not split-adjusted, flips around a coming split)"""
    u = np.load(D.parents[2] / "round19/rescue_stocks/data/us.npz"); ud = pd.to_datetime(u["day"]).values.astype("datetime64[D]"); i = pd.Index(ud).get_indexer(days); C = u["C"]; u_raw, u_o, u_dv = u["raw"], u["O"], u["DV"]; sy = {s: n for n, s in enumerate(u["sym"].astype(str))}
    def f(s):
        if s not in sy: return None
        c = np.where(i >= 0, C[np.maximum(i, 0), sy[s]], np.nan).astype("f8"); return c / pd.Series(c).ffill().shift(1).values - 1, np.where(i >= 0, u_raw[np.maximum(i, 0), sy[s]], np.nan), np.where(i >= 0, u_o[np.maximum(i, 0), sy[s]] / C[np.maximum(i, 0), sy[s]], np.nan), np.where(i >= 0, u_dv[np.maximum(i, 0), sy[s]], np.nan)
    return f
def tail(s, v):
    """the shared Yahoo file stops on different days in autumn 2026: finish a series from the other public price table"""
    e = np.flatnonzero(np.isfinite(v[1]))[-1]
    if e >= T - 1: return v, 0
    y = c.execute(f"select report_date::date d, open::double o, close::double c, volume::double v from '{O19}/defeatbeta/data/US/stock_prices.parquet' where symbol='{s}' and report_date>='2026-06-01' order by 1").df(); y["d"] = y.d.values.astype("datetime64[D]"); y = y.drop_duplicates("d").set_index("d").reindex(days); r = (y.c / y.c.ffill().shift(1) - 1).values; h = (np.arange(T) > e) & np.isfinite(r)
    return [np.where(h, a, b) for a, b in zip((r, y.c.values, (y.o / y.c).values, (y.c * y.v).values), v)], int(h.sum())
ZERO = [("STRZA", "2013-01-16"), ("LMCA", "2016-04-18"), ("EXPE", "2011-12-21"), ("ESRX", "2010-06-10")]          # spin-offs and one 2:1 split, not losses
if __name__ == "__main__":
    m = pd.read_parquet(D / "map.parquet"); cols = {}; miss = []
    for r in m.itertuples():
        a, b = max(0, ix(r.a)), min(T, ix(min(r.b, pd.Timestamp("2026-12-22"))))
        if r.tk in SAME and r.tk != "FOX" and r.tk != "GOOG": continue
        if r.tk in ("FOXA", "FOX", "NWSA"):
            cut = ix("2019-03-19")
            if a < cut: cols.setdefault(("c", int(np.flatnonzero(ck == "0001308161")[0])), []).append((r.tk, a, min(b, cut)))
            if b > cut: cols.setdefault(("y", "FOXA"), []).append((r.tk, max(a, cut), b))
            continue
        k = ("y", YH[r.tk]) if r.tk in YH else ("f", FT[r.tk]) if r.tk in FT else ("c", int(r.j)) if r.j == r.j else None
        (cols.setdefault(k, []).append((r.tk, a, b)) if k else miss.append((r.tk, str(r.a)[:10], str(r.b)[:10])))
    keys = list(cols); K = len(keys); print(K, "companies; without a price source:", miss); F = {k: np.full((T, K), np.nan, "f4") for k in ("R", "P", "O", "DV")}; M = np.zeros((T, K), bool); J = np.full(K, -1); nm = []; A = {k: arr(k) for k in F}; SEC = second(); swap = late = late2 = 0
    for n, k in enumerate(keys):
        for t, a, b in cols[k]: M[a:b, n] = True
        nm.append(cols[k][-1][0]); J[n] = k[1] if k[0] == "c" else -1
        v = [np.array(A[q][:, k[1]]) for q in ("R", "P", "O", "DV")] if k[0] == "c" else yh(k[1]) if k[0] == "y" else ftd(k[1])
        r2 = SEC(YS[k[1]] if k[0] == "c" else k[1]) if k[0] != "f" else None; v = [np.array(x) for x in v]
        if r2 is not None:
            h = np.isfinite(r2[0]) & np.isfinite(v[1]); swap += (np.abs(v[0][h] - r2[0][h]) > .01).sum(); e = np.flatnonzero(np.isfinite(v[1]))[-1]; g = np.isfinite(r2[0]) & (np.arange(T) > e); v[0] = np.where(h | g, r2[0], v[0]); late += int(g.sum() > 0)
            for q in (1, 2, 3): v[q] = np.where(g, r2[q], v[q])
        if k[0] != "f" and any(b >= T for _, a, b in cols[k]): v, m_ = tail(YS[k[1]] if k[0] == "c" else k[1], v); late2 += int(m_ > 0)
        if nm[-1] == "ESRX":            # Express Scripts got a new issuer number on 2 April 2012; the old one carries the years before
            o = int(np.flatnonzero(ck == "0000885721")[0]); cut = ix("2012-04-02"); old = [np.array(A[q][:, o]) for q in ("R", "P", "O", "DV")]; v = [np.r_[a[:cut], b[cut:]] for a, b in zip(old, v)]; v[0][cut:cut + 3] = 0
        for a, d in ZERO:
            if nm[-1] == a: v[0][ix(d)] = 0
        for q, x in zip(("R", "P", "O", "DV"), v): F[q][:, n] = x
    print("returns taken from the second source and different by over a point:", swap, "; series that stopped early and were finished from it:", late, ", from the third source:", late2)
    sys.path.insert(0, str(D.parents[2] / "round20/us_fundamentals")); import lib
    qq = {}
    for s in ("QQQ", "SPY", "BIL"): a = lib.etf(s); b = SEC(s)[0]; qq[s] = np.where(np.isfinite(b), b, a); print(s, "days that differ by over 0.2 points", int((np.abs(a - qq[s]) > .002).sum()), "first and last", [str(d) for d in days[np.abs(a - qq[s]) > .002][[0, -1]]] if (np.abs(a - qq[s]) > .002).any() else "")
    np.savez(D / "ndx.npz", days=days, key=np.array([str(k[1]) for k in keys]), name=np.array(nm), M=M, j=J, qqq=qq["QQQ"], spy=qq["SPY"], bil=qq["BIL"], **F)
    R, P = F["R"], F["P"]; yr = days.astype("datetime64[Y]").astype(int) + 1970; q = qq["QQQ"]; LP = pd.DataFrame(P).ffill().values
    for y in range(2010, 2027):
        s = yr == y; mm = M[s]; pr = np.isfinite(P[s]); ew = np.where(mm, R[s], np.nan); print(y, "members", int(mm.sum(1).mean()), "printed %.2f" % (pr & mm).sum().__truediv__(mm.sum()), "no print ever before %d" % (mm & ~np.isfinite(LP[s])).any(0).sum(), "EW %.1f%%" % (100 * (np.prod(1 + np.nanmean(ew, 1)) - 1)), "QQQ %.1f%%" % (100 * (np.prod(1 + q[s]) - 1)), "|r|>30%%: %d" % (np.abs(ew) > .3).sum())
    b = np.argwhere(M & (np.abs(R) > .3)); print([(str(days[t]), nm[k], round(float(R[t, k]), 2), round(float(P[t, k]), 1)) for t, k in b][:70])
