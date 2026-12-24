"""Daily candidate table: every US filer outside the S&P 1500 that could be picked, with what was known at that close, and whether a notice named it that evening.
 -> data/cand.parquet. usage: tab.py Y0 Y1 minimum_value(bn)"""
import sys
from panel import *
import duckdb
Y0, Y1, LOW = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]) * 1e9
M = np.load(D / "memb.npy", mmap_mode="r"); v = pd.read_parquet(D / "sp_events.parquet"); v = v[v.eff >= "2010-06-01"]
v["j"] = [col(t, e) for t, e in zip(v.t, v.eff)]; v = v[v.j >= 0]; v["e"] = [ix(d) for d in v.eff]; v["a"] = [ix(d, "right") if d == d else -1 for d in v.ann]; v["k"] = np.where(v.a > 0, v.a, v.e)
add, rem = v[v.side == "add"], v[v.side == "rem"]
named = {}      # (first session after the notice, column) -> index
for r in add.itertuples():
    if r.a > 0: named[(r.a, r.j)] = int(r.ix)
# known to be in or on the way in: from the notice on
IN = np.zeros((T, N), bool)
for a in range(0, T, 500): IN[a:a + 500] = np.asarray(M[a:a + 500]) > 0
for r in add.itertuples(): IN[r.k:max(r.e, r.k) + 1, r.j] = True
_m = np.load(D / "mc2.npz"); MJ, MB = _m["J"], _m["B"]
LEFT = np.full(N, -9999); lefts = sorted((r.e, r.j) for r in rem.itertuples())
c = duckdb.connect(); c.execute("set memory_limit='500MB'; set threads=2")
sic = c.execute(f"select cik, any_value(sic) sic from '{U}/idx.parquet' where sic<>'' group by 1").df().set_index("cik").sic.reindex(ciks); sic = pd.to_numeric(sic, errors="coerce").fillna(0).values.astype(int)
fl = c.execute(f"""select substr(source_folder,4,10) cik, filed::date f, max(try_cast(val_dec as double)) v from '{U}/facts/EntityPublicFloat.parquet' where try_cast(val_dec as double)>1e6 group by 1,2 order by 1,2""").df(); fl["i"] = np.searchsorted(days, fl.f.values.astype("datetime64[D]"), side="right"); fl["j"] = fl.cik.map(CK); fl = fl.dropna().sort_values("i")
pr = pd.read_parquet(D / "prof.parquet").sort_values("i"); pr["j"] = pr.cik.map(CK); fr = np.argmax(np.isfinite(np.asarray(P[:, :], "f4")), axis=0)      # first price
Q1, TT, PI, FLT, SINCE = np.full(N, np.nan), np.full(N, np.nan), np.full(N, -9999), np.full(N, np.nan), np.full(N, -1)
s0, s1 = ix(f"{Y0}-01-01"), min(ix(f"{Y1}-12-31", "right"), T); ip = il = iw = 0; pv = pr[["i", "j", "q1", "ttm"]].values; fv = fl[["i", "j", "v"]].values; out = []
R1 = np.nan_to_num(np.asarray(R[max(0, s0 - 260):s1], "f4")); L = np.cumsum(np.log1p(np.clip(R1, -.95, 5)), axis=0); off = max(0, s0 - 260); DD = {}
for s in range(s0, s1):
    while ip < len(pv) and pv[ip, 0] < s:      # filed on day s counts from the next session: many filings come after the close
        j = int(pv[ip, 1]); Q1[j], TT[j], PI[j] = pv[ip, 2], pv[ip, 3], pv[ip, 0]; ok = pv[ip, 2] > 0 and pv[ip, 3] > 0; SINCE[j] = (SINCE[j] if SINCE[j] >= 0 else pv[ip, 0]) if ok else -1
        ip += 1
    while il < len(fv) and fv[il, 0] <= s: FLT[int(fv[il, 1])] = fv[il, 2]; il += 1
    while iw < len(lefts) and lefts[iw][0] <= s: LEFT[lefts[iw][1]] = lefts[iw][0]; iw += 1
    m = np.array(MC[s], "f8"); m[MJ] = np.where(np.isfinite(m[MJ]), m[MJ], MB[s]); p = np.asarray(P[s], "f8"); dv = np.asarray(DV20[s], "f8"); g = np.asarray(M[s])
    u = np.isfinite(p) & (LAST >= s) & (m >= LOW) & ~IN[s] & (dv > 1e6) & (sic != 6770) & (s - PI < 200); u = np.flatnonzero(u)
    if not len(u): continue
    q = [np.sort(np.log(m[(g == i) & (m > 0)])) for i in (500, 400, 600)]; lm = np.log(m[u]); a = s - off
    d = dict(s=np.full(len(u), s), j=u, lm=lm, pr=np.log(p[u]), to=np.log(dv[u] * 252 / m[u]), q1=Q1[u] / m[u], ttm=TT[u] / m[u], since=np.where(SINCE[u] >= 0, s - SINCE[u], -1), age=s - fr[u], fil=s - PI[u], flt=FLT[u], left=np.minimum(s - LEFT[u], 9999), sic=sic[u],
             r21=L[a, u] - L[a - 21, u] if a >= 21 else 0, r126=L[a, u] - L[a - 126, u] if a >= 126 else 0, r252=L[a, u] - L[a - 252, u] if a >= 252 else 0)
    for i, x in zip((500, 400, 600), q): d[f"p{i}"] = np.searchsorted(x, lm) / len(x) if len(x) > 50 else np.full(len(u), np.nan)
    d["y"] = np.array([named.get((s + 1, j), 0) for j in u]); 
    if s + 1 < T: r = np.nan_to_num(np.asarray(R[s + 1, u], "f8")); o = np.asarray(O[s + 1, u], "f8"); ok = np.isfinite(o) & (o > .3) & (o < 3); d["on"] = np.where(ok, (1 + r) * np.where(ok, o, 1) - 1, np.nan); d["r1"] = r
    else: d["on"] = d["r1"] = np.full(len(u), np.nan)
    out.append(pd.DataFrame(d).astype({k: "float32" for k in d if k not in ("s", "j", "sic", "y")}))
x = pd.concat(out, ignore_index=True).astype({"s": "int32", "j": "int32", "sic": "int32", "y": "int16"}); x.to_parquet(D / f"cand_{Y0}_{Y1}.parquet")
print(len(x), "rows", x.s.nunique(), "sessions, candidates a day", round(len(x) / x.s.nunique()), "named", (x.y > 0).sum(), x[x.y > 0].groupby("y").agg(n=("s", "size"), on=("on", "mean"), med=("on", "median")).round(4).to_dict("index"))
z0 = add[(add.a > s0) & (add.a <= s1)]; got = set(zip(x.s[x.y > 0] + 1, x.j[x.y > 0])); lost = [(r.ann.date().isoformat(), r.ix, r.t) for r in z0.itertuples() if (r.a, r.j) not in got and not M[r.a - 1, r.j]]
print("named from outside but not in the table", len(lost), lost[-40:])
