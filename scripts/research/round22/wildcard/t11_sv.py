"""Share of a stock's off-exchange volume that was sold short (FINRA, Nasdaq trade reporting), one Wednesday a week, known that evening. Traded one full session later."""
from us import *
f = D / "sv.parquet"
if not f.exists():
    tk = duckdb.sql(f"select lpad(cast(cik as varchar),10,'0') cik, regexp_replace(tk,'[^A-Z]','','g') sym, min(a) a, max(b) b, sum(n) n from '{U}/tk.parquet' group by 1,2").df(); pos = {str(x).zfill(10): i for i, x in enumerate(ciks)}
    tk["j"] = tk.cik.map(pos); tk = tk.dropna(subset=["j"]).sort_values("n"); tk["a"] = pd.to_datetime(tk.a); tk["b"] = pd.to_datetime(tk.b); o = []; empty = 0
    for p in sorted((D / "sv").glob("*.txt")):
        if p.stat().st_size < 1000: empty += 1; continue
        x = pd.read_csv(p, sep="|", usecols=["Symbol", "ShortVolume", "TotalVolume"], dtype={"Symbol": str}).dropna(); x.columns = ["sym", "sv", "tv"]; s = pd.Timestamp(p.stem); x = x[x.sym.str.fullmatch(r"[A-Z]+")]
        x = x.merge(tk[["sym", "j", "a", "b", "n"]], on="sym"); x = x[(s >= x.a - pd.Timedelta(days=250)) & (s <= x.b + pd.Timedelta(days=250))].sort_values("n").drop_duplicates("j", keep="last"); x["s"] = s; o.append(x[["s", "j", "sv", "tv"]].astype({"j": int, "sv": "float32", "tv": "float32"}))
    o = pd.concat(o); o.to_parquet(f); print("days", o.s.nunique(), "empty files", empty)
o = pd.read_parquet(f); o["r"] = o.sv / o.tv; print("median short share by year", o.groupby(o.s.dt.year).r.median().round(2).to_dict(), "names", o.groupby(o.s.dt.year).size().div(o.groupby(o.s.dt.year).s.nunique()).round().astype(int).to_dict())
G = {}
for s, x in o.groupby("s"):
    v = np.full(N, np.nan); k = x.tv.values > 5000; v[x.j.values[k]] = x.r.values[k]; G[int(np.searchsorted(days, np.datetime64(s.date()))) + 1] = v
ts = [t for t in sorted(G) if 60 < t < T - 1]; ix = {t: i for i, t in enumerate(ts)}
def one(t): return G[t]
def own(t):   # against the stock's own last 26 Wednesdays
    i = ix[t]
    if i < 26: return np.full(N, np.nan)
    p = np.array([G[ts[k]] for k in range(i - 26, i)]); 
    with np.errstate(all="ignore"): return (G[t] - np.nanmean(p, 0)) / np.nanstd(p, 0)
def four(t):
    i = ix[t]; return np.nanmean([G[ts[k]] for k in range(max(0, i - 3), i + 1)], 0)
if __name__ == "__main__":
    import warnings; warnings.filterwarnings("ignore")
    for nm, u in {"2bn+": dict(mc=(2e9, 1e13), dv=1e7), "300m-2bn": dict(mc=(3e8, 2e9)), "50-300m": dict(mc=(5e7, 3e8), dv=3e5, px=2)}.items():
        for lab, g in (("day", one), ("own", own), ("4 weeks", four)):
            for h in (5, 21): show(f"SV {lab} {nm} h{h}", xsec(g, ts, h, 10, **u), h, 5)
