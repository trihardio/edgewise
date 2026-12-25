"""Rank every bad morning of a drug company with a ridge refitted each January on closed earlier events: which ones go on falling? Facts known at the opening."""
from t3_miss import *
from bad_news import avg
d = pd.read_parquet(W / "e_gd.parquet"); d = d[(d.p >= 1) & (d.mc >= 2e7) & (d.mc < 2e9) & (d.gap > -3) & (d.op == 1) & (d.dv > 3e5) & (d.gap < np.log(.92))].copy().reset_index(drop=True); I = d["items"]; d["pa"] = d.p * np.exp(d.gap); d = d[d.pa >= 1].reset_index(drop=True); I = d["items"]
d["f2"] = [np.nanmax([a, FEE[min(int(k) + 1, T - 1), int(j)]]) for a, k, j in zip(d.fee, d.k, d.j)]
def flag(ns):
    f = pd.concat([hits(n)[["j", "k"]] for n in ns]).drop_duplicates(); s = set(zip(f.j.tolist(), f.k.tolist())); return np.array([(a, b) in s for a, b in zip(d.j, d.k)], float)
form = duckdb.sql(f"select cik, form, fd::date d from '{F19}/cat.parquet' where form in ('424B5','424B4','424B3','S-3','S-1')").df(); form["j"] = form.cik.map(JX); form = form.dropna(subset=["j"]); form["i"] = np.searchsorted(days, form.d.values.astype("datetime64[D]")); FG = {(a, b): np.sort(g.i.values) for (a, b), g in form.groupby([form.j.astype(int), "form"])}
def last(f, w): return np.array([(lambda x: x is not None and ((x < k) & (x >= k - w)).any())(FG.get((j, f))) for j, k in zip(d.j, d.k)], float)
X = pd.DataFrame({"gap": d.gap.clip(-1.5, 0), "gap2": d.gap.clip(-1.5, 0) ** 2, "news": (I.str.contains("8.01|7.01") & ~I.str.contains("2.02|3.02|1.01")).astype(float), "er": I.str.contains("2.02", regex=False).astype(float), "deal": I.str.contains("1.01|3.02").astype(float), "fail": flag(["trialmiss", "fail1", "fail2", "futil"]), "ref": flag(["crl2"]), "m21": d.m21.clip(-1, 1), "m126": d.m126.clip(-2, 2), "mc": np.log(d.mc), "mca": np.log(d.mc) + d.gap, "p": np.log(d.pa), "sd": d.sd.fillna(.05).clip(0, .2), "fee": np.log(d.f2), "to": np.log((d.dv / d.mc).clip(1e-5, 1)), "b5": last("424B5", 63), "s3": last("S-3", 126)}); X["gn"] = X.gap * X.news
print("rows", len(d), X.mean().round(2).to_dict()); d["sc"] = np.nan
for y in range(2014, 2027):
    k0 = np.searchsorted(yr, y); tr = (d.k + 22 < k0).values; te = (d.y == y).values; pr = 0
    for h in (5, 10, 21):
        t = d[f"x{h}"].clip(-.6, .6).values; ok = tr & np.isfinite(t); A = X.values[ok]; mu, sg = A.mean(0), A.std(0) + 1e-9; A = np.c_[(A - mu) / sg]; b = np.linalg.solve(A.T @ A + 60 * np.eye(A.shape[1]), A.T @ (t[ok] - t[ok].mean())); pr = pr + (((X.values[te] - mu) / sg) @ b + t[ok].mean()) / 3
    d.loc[te, "sc"] = pr
s = d[d.sc.notna()].copy(); hs = (1, 5, 10, 21); s["q"] = s.groupby("y").sc.rank(pct=True)
for i in range(5): line(s[(s.q > i / 5) & (s.q <= (i + 1) / 5)], f"fifth {i+1} (1 = should fall most)", hs)
d.to_parquet(W / "e_rank.parquet"); print("weights, last year", dict(zip(X.columns, b.round(3))))
A0 = int(np.searchsorted(yr, 2014))
for thr in (0, -.03, -.05, -.08):
    q = s[(s.sc < thr) & (s.f2 < .5)]; V = {H: sim(q, H) for H in (5, 10, 21)}; C = {H: sim(q, H, cost=2, borrow=2) for H in (5, 10, 21)}; show(f"score<{thr} mean of holds", avg(V), avg(C), A0)
q = s[(X.news[s.index] == 1) & (s.gap < np.log(.9)) & (s.f2 < .5)]; show("rule as in final.py, opening, from 2014", avg({H: sim(q, H) for H in (5, 10, 21)}), avg({H: sim(q, H, cost=2, borrow=2) for H in (5, 10, 21)}), A0)
