"""Own event list: every 8-K item, pair, 'A not B', amendment, Friday evening, other form, phrase -> data/ev.parquet (i = column in p.npz, k = first session that could trade it, ty)"""
import numpy as np, pandas as pd, duckdb, glob, itertools
from pathlib import Path
H = Path(__file__).parent / "data"; L = Path(__file__).parents[1] / "us_text/data"; U = Path(__file__).parents[2] / "round19/us_factory/data"
z = np.load(H / "p.npz"); days = z["days"].astype("datetime64[D]"); J = z["J"]; ciks = z["ciks"]; T = len(days); inv = np.full(12842, -1); inv[J] = np.arange(len(J)); cik2 = {c: i for i, c in enumerate(ciks)}
k8 = duckdb.sql(f"select j,am,et,items from '{L}/k8.parquet'").df(); print("8-K", len(k8)); print("hours ET", k8.et.dt.hour.value_counts().sort_index().to_dict())
k8["i"] = inv[k8.j.values]; k8 = k8[k8.i >= 0]; d0 = k8.et.values.astype("datetime64[D]"); mins = k8.et.dt.hour * 60 + k8.et.dt.minute
k8["k"] = np.where(mins.values < 570, np.searchsorted(days, d0, "left"), np.searchsorted(days, d0, "right")); fri = (k8.et.dt.day_of_week == 4) & (mins >= 16 * 60)
sets = [frozenset(a.split(",")) - {"9.01"} for a in k8["items"].fillna("")]; ii, kk = k8.i.values, k8.k.values; out = []
def add(ty, m): out.append(pd.DataFrame(dict(i=ii[m], k=kk[m], ty=ty)))
am = k8.am.values.astype(bool); add("8-K amended", am); add("8-K Friday evening", fri.values & ~am)
from collections import defaultdict
by = defaultdict(list)
for n, s in enumerate(sets):
    if am[n]: continue
    ss = sorted(s)
    for a in ss: by["8-K " + a].append(n)
    for a, b in itertools.combinations(ss, 2): by[f"8-K {a}+{b}"].append(n)
    for a, b in (("1.01", "2.01"), ("1.01", "2.03"), ("2.03", "2.01"), ("3.02", "2.01"), ("3.02", "2.03"), ("5.02", "2.01"), ("5.02", "2.03")):
        if a in s and b not in s: by[f"8-K {a} not {b}"].append(n)
    if "3.02" in s and "1.01" in s and "2.03" not in s: by["8-K 3.02+1.01 not 2.03"].append(n)
    if "5.06" in s: by["x5.06"].append(n)
for ty, v in by.items():
    if len(v) >= 100: add(ty, np.array(v))
F = {"10-K/A": ["10-K/A"], "10-Q/A": ["10-Q/A"], "13D": ["SC 13D", "SCHEDULE 13D"], "13D/A": ["SC 13D/A", "SCHEDULE 13D/A"], "13G": ["SC 13G", "SCHEDULE 13G"], "13G/A": ["SC 13G/A", "SCHEDULE 13G/A"], "144": ["144"], "25": ["25", "25-NSE"], "8-A": ["8-A12B", "8-A12G"], "D": ["D"], "NT": ["NT 10-K", "NT 10-Q"], "S-8POS": ["S-8 POS"], "SC TO-I": ["SC TO-I"], "CT": ["CT ORDER"], "POS AM": ["POS AM"]}
for a in "424B3 424B4 424B5 424B7 425 6-K ARS DEFA14A DFAN14A EFFECT PX14A6G RW S-1 S-3 S-3ASR S-4 S-8 SD".split() + ["PRE 14A"]: F[a] = [a]
rv = {f: "form " + n for n, v in F.items() for f in v}; fl = ",".join(f"'{f}'" for f in rv)
fo = duckdb.sql(f"select distinct cik,form,fd::date fd from '{U}/cat.parquet' where form in ({fl}) and fd::date>='2009-12-01'").df(); print("forms", len(fo), fo.fd.max())
fo["i"] = fo.cik.map(cik2); fo = fo.dropna(subset=["i"]); out.append(pd.DataFrame(dict(i=fo.i.astype(int).values, k=np.searchsorted(days, fo.fd.values.astype("datetime64[D]"), "right"), ty=fo.form.map(rv).values)))
for tag in sorted({Path(f).stem.rsplit("_", 1)[0] for f in glob.glob(str(L / "fts/*.parquet"))}):
    x = pd.concat([d for d in (pd.read_parquet(f, columns=["cik", "fd"]) for f in glob.glob(str(L / f"fts/{tag}_*.parquet"))) if len(d)]).drop_duplicates(); x["fd"] = pd.to_datetime(x.fd); x["i"] = x.cik.map(cik2); x = x.dropna(subset=["i"])
    out.append(pd.DataFrame(dict(i=x.i.astype(int).values, k=np.searchsorted(days, x.fd.values.astype("datetime64[D]"), "right"), ty="says " + tag)))
e = pd.concat(out).drop_duplicates(["i", "k", "ty"]).sort_values(["ty", "i", "k"]).reset_index(drop=True)
g = e.groupby(["ty", "i"], sort=False).k; e["since"] = g.diff().fillna(9999).astype(int); e = e[(e.k < T)]
e.to_parquet(H / "ev.parquet"); print(len(e), e.ty.nunique(), "fresh", (e.since > 21).mean())
