"""Shared loader: round 20 us_text base (panel, fills, returns) for small companies. Everything read-only there; our files go to ./data."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
ME = Path(__file__).resolve().parent; RS = ME.parents[1]; sys.path.insert(0, str(RS / "round20/us_text"))
from base import *
UT = RS / "round20/us_text/data"; F19 = RS / "round19/us_factory/data"; UF = RS / "round20/us_fundamentals/data"; W = ME / "data"
ym = days.astype("datetime64[M]").astype(int)
def cm(x, k, cl=None):
    """mean, t by independent entry month"""
    x = np.asarray(x, float); ok = np.isfinite(x); x = np.clip(x[ok], -1, 3); m = ym[np.asarray(k)[ok]]
    if len(x) < 30: return np.nan, np.nan, len(x)
    mu = x.mean(); g = pd.Series(x - mu).groupby(m).sum().values; return mu, mu / (np.sqrt((g ** 2).sum()) / len(x)), len(x)
def fresh(e, gap):
    """keep an event only if the same stock had none in the `gap` sessions before"""
    e = e.sort_values(["j", "k"]); p = e.groupby("j").k.shift(1); return e[~(e.k - p <= gap)]
def _end2():
    """round 19's panel calls a last print 'unexplained' when no Form 4 shows a deal, and a long then loses half. Many of those were takeovers: repaired here with merger 8-Ks, merger proxies and tender offers. True = no loss to book"""
    f_ = W / "end_ok.npy"
    if f_.exists(): return np.load(f_)
    j = np.flatnonzero((END == 2) & (LAST < T - 1)); k8 = pd.read_parquet(UT / "k8.parquet", columns=["j", "k", "items"]); k8 = k8[k8.j.isin(j)]; k8["d"] = k8.k - LAST[k8.j.values]; it = k8["items"].fillna("")
    f = duckdb.sql(f"select cik, form, fd::date d from '{F19}/cat.parquet' where form in ('DEFM14A','PREM14A','DEFM14C','25-NSE','25','15-12G','15-12B','15-15D','425','SC TO-T','SC 14D9','SC 13E3','10-Q','10-K','S-4')").df(); f["j"] = f.cik.map(JX); f = f.dropna(subset=["j"]); f["j"] = f.j.astype(int); f["d"] = np.searchsorted(days, f.d.values.astype("datetime64[D]")) - LAST[f.j.values]; S = lambda q: np.isin(np.arange(N), q.j.unique())
    closed = S(k8[it.str.contains("2.01", regex=False) & it.str.contains("3.01|3.03|5.01") & k8.d.between(-10, 15)]) | S(k8[it.str.contains("5.01", regex=False) & k8.d.between(-10, 15)]); prox = S(f[f.form.isin(["DEFM14A", "PREM14A", "DEFM14C", "425", "SC TO-T", "SC 14D9", "SC 13E3", "S-4"]) & f.d.between(-260, 5)]); out = S(f[f.form.isin(["15-12G", "15-12B", "15-15D", "25-NSE", "25"]) & f.d.between(-20, 60)]); bk = S(k8[it.str.contains("1.03", regex=False) & k8.d.between(-260, 60)]); rep = S(f[f.form.isin(["10-Q", "10-K"]) & (f.d > 90)])
    ok = (END == 2) & (LAST < T - 1) & ~bk & (closed | (prox & out)); np.save(f_, ok); return ok
ENDOK = _end2()
def clong(j): return CS[:, j] if ENDOK[j] else CL[:, j]
