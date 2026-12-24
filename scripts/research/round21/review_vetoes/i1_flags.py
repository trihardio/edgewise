"""Reviewer's own Jakarta flags from raw files, in the lab's long format (kind, code, d0 = date at whose close it is known, n sessions, d1 last day)."""
import glob, json, re
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; R20 = H.parents[1] / "round20"; out = []
def add(kind, code, d0, n=60, d1=pd.NaT): out.append(pd.DataFrame(dict(kind=kind, code=list(code), d0=pd.to_datetime(np.asarray(d0)), n=n, d1=d1)))
# --- ownership filings: direction from shares before and after, not from the trade lines the lab uses
x = pd.read_parquet(R20 / "idx_ownership/data/lk/parsed.parquet"); x = x[x.n0.notna() & x.n1.notna()].copy(); t = x.body.fillna("").str.lower()
bad = t.str.contains("repo|gadai|jaminan|pojk|mesop|msop|esop|remunerasi|tantiem|bonus|insentif|program") | x.who.fillna("").str.contains("SEKURITAS|SECURITIES", case=False)
o = pd.read_parquet(R20 / "idx_ownership/data/lk/parsed_old.parquet"); print("old filings", o.shape, list(o.columns), o.t.min(), o.t.max())
o = o[o.lines > 0]; ot = o.why.fillna("").str.lower(); obad = ot.str.contains("repo|gadai|jaminan|pojk|mesop|msop|esop|remunerasi|tantiem|bonus|insentif|program") | o.broker
oi = o.cat.fillna("").str.contains("Direksi|Komisaris")
late = lambda s: s.dt.normalize() + pd.to_timedelta((s.dt.hour >= 16).astype(int), "D")
for k, q, p in (("dirsell", x[~bad & (x.insider == "Ya") & (x.n1 < x.n0)], o[~obad & oi & (o.sell > o.buy)]), ("holdsell", x[~bad & (x.insider != "Ya") & (x.n1 < x.n0)], o[~obad & ~oi & (o.sell > o.buy)]), ("dirbuy", x[~bad & (x.insider == "Ya") & (x.n1 > x.n0)], o[~obad & oi & (o.buy > o.sell)])):
    add(k, q.code, late(q.t)); add(k, p.code, late(p.t))
# --- letters and board from the daily remark
r = pd.read_parquet(R20 / "wildcard/data/idx_rm.parquet", columns=["s", "rm", "d"]).sort_values(["s", "d"]).reset_index(drop=True); r["s"] = r.s.astype(str).str[-4:]
same = r.s.eq(r.s.shift()); L = r.rm.str[18:]; bd = r.rm.str[4]
for k in "EXL":
    h = L.str.contains(k); st = h & same & ~h.shift(fill_value=False); add("let" + k, r[st].s, r[st].d)
h = L.str.contains("E"); g = (h.ne(h.shift()) | ~same).cumsum()[h]; z = r[h].groupby(g).agg(s=("s", "first"), a=("d", "min"), b=("d", "max")); add("hasE", z.s, z.a, 0, z.b.to_numpy())
f = bd.eq("4") & same & ~bd.shift().eq("4"); add("fca", r[f].s, r[f].d)
# --- LQ45 (character 6) and IDX30 (character 7) membership: which characters mean "member" from the count (45 and 30 names)
q = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(R20 / "idx_links/data/rem/*.parquet")))]); q = q[q.rem.str.len() == 30].copy(); q["ym"] = q.date.dt.to_period("M"); q = q[q.date.eq(q.groupby("ym").date.transform("max"))]
lists = json.load(open(R20 / "idx_links/data/lists18.json"))
for k, i, n in (("LQ45", 5, 45), ("IDX30", 6, 30)):
    ref = {}
    for a, Lx in lists[k].items():
        e = (pd.Timestamp(a) + pd.offsets.MonthBegin(1)).to_period("M"); w = q[q.ym == e]
        for c, m in zip(w.rem.str[i], w.code.isin(Lx)): ref.setdefault(c, []).append(m)
    mem = {c for c, m in ref.items() if np.mean(m) > .5}; M = q.assign(m=q.rem.str[i].isin(mem)).pivot(index="ym", columns="code", values="m"); print(k, sorted(mem), "names a month", M.sum(axis=1).astype(int).value_counts().head(4).to_dict(), "last", M.index[-1])
    M = M.astype("boolean"); p = M.shift()
    for kind, X in (("join", M & ~p), ("leave", ~M & p)):
        w = X.fillna(False).stack(); w = w[w]; add(kind, [c for _, c in w.index], [ym.start_time - pd.Timedelta(days=1) for ym, _ in w.index])
# --- MSCI: raw event tables of the links lab
import sys; sys.path.insert(0, str(R20 / "idx_links")); sys.dont_write_bytecode = True
from msci_book import events
e = events(); a, b = e[e.flow == "SELL"], e[e.flow == "BUY"]; add("msciout", a.code, a.announce, 0, (a.effective - pd.Timedelta(days=1)).to_numpy()); add("mscijoin", b.code, b.effective)
F = pd.concat(out, ignore_index=True).drop_duplicates(["kind", "code", "d0"]); F["code"] = F.code.astype(str).str[-4:]; F.to_parquet(H / "data/my_idx_flags.parquet")
G = pd.read_parquet(H.parent / "vetoes/data/idx_flags.parquet")
for k in F.kind.unique():
    u, v = (set(zip(y[y.kind == k].code, y[y.kind == k].d0)) for y in (F, G)); print(f"{k:9s} mine {len(u):5d} lab {len(v):5d} shared {len(u & v):5d}  first {min(d for _, d in u).date()} last {max(d for _, d in u).date()}")
