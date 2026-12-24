"""Short interest of every listed share (FINRA, twice a month). Known from the 9th business day after settlement (printed on the 8th)."""
from us import *
import csv
f = D / "si.parquet"
tk = duckdb.sql(f"select lpad(cast(cik as varchar),10,'0') cik, regexp_replace(tk,'[^A-Z]','','g') sym, min(a) a, max(b) b, sum(n) n from '{U}/tk.parquet' group by 1,2").df(); pos = {str(x).zfill(10): i for i, x in enumerate(ciks)}
tk["j"] = tk.cik.map(pos); tk = tk.dropna(subset=["j"]).sort_values("n"); tk["a"] = pd.to_datetime(tk.a); tk["b"] = pd.to_datetime(tk.b)
if not f.exists():
    o = []
    for p in sorted((D / "si").glob("*.csv")):
        L = p.read_text(encoding="latin1").splitlines(); r = [[c.strip('"') for c in l.split("|")] for l in L]; h = r[0]; x = pd.DataFrame([q for q in r[1:] if len(q) == len(h)], columns=h)
        if len(x) < 5000: print("odd file", p.name, len(x), len(L)); continue
        x = x[["symbolCode", "marketClassCode", "currentShortPositionQuantity", "averageDailyVolumeQuantity"]].copy(); x.columns = ["sym", "mk", "si", "adv"]; x["si"] = pd.to_numeric(x.si, errors="coerce"); x["adv"] = pd.to_numeric(x.adv, errors="coerce"); x["s"] = pd.Timestamp(p.stem); x["sym"] = x.sym.str.replace(r"[^A-Z]", "", regex=True)
        x = x[x.mk != "OTC"].merge(tk[["sym", "j", "a", "b", "n"]], on="sym"); x = x[(x.s >= x.a - pd.Timedelta(days=250)) & (x.s <= x.b + pd.Timedelta(days=250))].sort_values("n").drop_duplicates(["sym"], keep="last").drop_duplicates("j", keep="last"); o.append(x[["s", "j", "mk", "si", "adv"]])
    o = pd.concat(o); o["j"] = o.j.astype(int); o.to_parquet(f)
o = pd.read_parquet(f); print("dates", o.s.nunique(), o.s.min().date(), o.s.max().date(), "names a date by year", o.groupby(o.s.dt.year).size().div(o.groupby(o.s.dt.year).s.nunique()).round().to_dict())
G = {}
for s, x in o.groupby("s"):
    v = np.full(N, np.nan); v[x.j.values] = x.si.values; a = np.full(N, np.nan); a[x.j.values] = x.adv.values; q = np.zeros(N, bool); q[x.j.values] = x.mk.isin(["NNM", "SC", "NGS", "NCM", "NGM"]).values; G[int(np.searchsorted(days, np.datetime64(s.date()))) + 10] = (v, a, q)
ts = [t for t in sorted(G) if t < T - 1]
def sh(t): 
    with np.errstate(all="ignore"): return np.array(MC[t - 1]) / np.array(P[t - 1])
def sig(kind, nas=False):
    def get(t):
        v, a, q = G[t]
        with np.errstate(all="ignore"):
            if kind == "ratio": s = v / sh(t)
            elif kind == "cover": s = v / a
            else:
                k = ts.index(t)
                if k < 6: return np.full(N, np.nan)
                s = (v - G[ts[k - 6]][0]) / sh(t)
        return np.where(q, s, np.nan) if nas else s
    return get
if __name__ == "__main__":
    for nm, u in {"2bn+": dict(mc=(2e9, 1e13), dv=1e7), "300m-2bn": dict(mc=(3e8, 2e9)), "50-300m": dict(mc=(5e7, 3e8), dv=3e5, px=2)}.items():
        for nas in (False, True):
            for k in ("ratio", "cover", "change"):
                show(f"SI {k} {nm} {'Nasdaq' if nas else 'all'} h21", xsec(sig(k, nas), ts, 21, 10, **u), 21, 10.5)
