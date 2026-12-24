"""Downloads of a software company's own npm packages against its share: does faster use by developers come before the price? Monthly ranks, survivor-free prices."""
import json
from us import *
from pk import PK
OLD = {"XYZ": "SQ", "GOOGL": "GOOG", "KVYO": "KVYO"}
ser = {}
for f in (D / "npm").glob("*.json"):
    x = json.loads(f.read_text()); d = pd.Series(x["d"], dtype=float); d.index = pd.to_datetime(d.index); ser.setdefault(x["t"], []).append(d.sort_index())
tk = duckdb.sql(f"select lpad(cast(cik as varchar),10,'0') cik, regexp_replace(tk,'[^A-Z]','','g') sym, sum(n) n from '{U}/tk.parquet' group by 1,2").df().sort_values("n").drop_duplicates("sym", keep="last").set_index("sym").cik; pos = {str(x).zfill(10): i for i, x in enumerate(ciks)}
J = {}
for t in ser:
    c = tk.get(t, tk.get(OLD.get(t, ""), None))
    if c in pos: J[t] = pos[c]
print("companies with packages", len(ser), "with prices", len(J), "missing", sorted(set(ser) - set(J)))
cal = pd.date_range("2015-02-01", "2026-12-22"); W = {t: sum(d.reindex(cal).fillna(0) for d in v).rolling(28).sum() for t, v in ser.items()}; W = pd.DataFrame(W); W = W.where(W > 2000)
L = np.log(W); npmw = L.diff(28).median(axis=1)
SIG = {"growth 12m": L.diff(364), "growth 3m": L.diff(91), "growth 1m": L.diff(28), "speed-up (3m less own year)": L.diff(91) - L.diff(364) / 4, "same quarter speed-up": L.diff(91) - L.shift(364).diff(91)}
ts = np.flatnonzero(pd.Series(pd.to_datetime(days)).dt.month.diff().ne(0).values & (days >= np.datetime64("2016-03-01")) & (days < np.datetime64("2026-11-25")))
for nm, S in SIG.items():
    for h in (21, 63):
        o = []
        for t in ts:
            if t + h >= T: continue
            s = S.loc[pd.Timestamp(days[t]) - pd.Timedelta(days=3)]; j = np.array([J[k] for k in s.index if k in J and np.isfinite(s[k])]); v = np.array([s[k] for k in s.index if k in J and np.isfinite(s[k])]); 
            if len(j) < 9: continue
            m = ok(t, mc=(3e8, 1e13), dv=2e6, px=3)[j]; j, v = j[m], v[m]
            if len(j) < 9: continue
            f = fwd(t, h)[j]; r = pd.Series(v).rank(pct=True).values; o.append((days[t], f[r > 2 / 3].mean() - f.mean(), f[r <= 1 / 3].mean() - f.mean(), pd.Series(v).corr(pd.Series(f), method="spearman"), len(j)))
        o = pd.DataFrame(o, columns="d hi lo ic n".split()); y = pd.to_datetime(o.d).dt.year; k = (h / 21) ** .5
        print(f"{nm} h{h}: months {len(o)} names {o.n.mean():.0f} | top third {o.hi.mean()*1e4:+.0f}bp t {tst(o.hi)/k:.1f}, bottom {o.lo.mean()*1e4:+.0f}bp t {tst(o.lo)/k:.1f}, rank corr {o.ic.mean():.3f} t {tst(o.ic)/k:.1f} | top less bottom to 2020 {(o.hi-o.lo)[y<=2020].mean()*1e4:+.0f}, since {(o.hi-o.lo)[y>2020].mean()*1e4:+.0f}", flush=True)
