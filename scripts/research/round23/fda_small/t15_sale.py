"""Share sales (424B) of small drug companies: the filing's own clock from round 19's filing list (accepted time to 2025-02, date only after), then 1 to 63 sessions."""
from book import *
c = ciks[DRUG]; f = duckdb.sql(f"select cik, form, fd::date fd, min(acc) acc from '{F19}/idx.parquet' where form in ('424B5','424B4','424B3','424B2','S-3','S-1','EFFECT') and cik in ({','.join(repr(str(x)) for x in c)}) group by 1,2,3").df()
g = duckdb.sql(f"select cik, form, fd::date fd from '{F19}/cat.parquet' where form in ('424B5','424B4','424B3','424B2','S-3','S-1','EFFECT') and cik in ({','.join(repr(str(x)) for x in c)}) and fd::date>'2025-02-14' group by 1,2,3").df(); f = pd.concat([f, g]); f["j"] = f.cik.map(JX).astype(int)
t = pd.to_datetime(f.acc.str[:19], errors="coerce"); d = pd.to_datetime(f.fd).values.astype("datetime64[D]"); late = (t.dt.hour * 60 + t.dt.minute).fillna(1200).values >= 565; ad = np.where(t.notna(), t.values.astype("datetime64[D]"), d); f["k"] = np.where(late, np.searchsorted(days, ad, side="right"), np.searchsorted(days, ad)); f["m"] = (t.dt.hour * 60 + t.dt.minute).values
print("424B5 hour of acceptance", (f[f.form == "424B5"].m // 60).value_counts().sort_index().to_dict()); hs = (1, 3, 5, 10, 21, 42, 63)
for fm in ("424B5", "424B4", "424B3", "S-3", "S-1"):
    q = f[f.form == fm].sort_values(["j", "k"]).drop_duplicates(["j", "k"]).copy(); q["since"] = q.k - q.groupby("j").k.shift(1); q = q[~(q.since <= 21)]; q["sess"] = -1; e = study(q[["j", "k", "sess"]], hs); e.to_parquet(W / f"e_{fm}.parquet"); u = e[(e.p >= 1) & (e.mc >= 2e7) & (e.mc < 2e9)]; line(u, f"{fm} first in 21", hs)
    if fm == "424B5":
        r = u.copy(); prev = r.m5
        for nm, m in (("fell 10%+ in 5 days", r.m5 < -.1), ("flat", r.m5.between(-.1, .1)), ("rose 10%+ in 5 days", r.m5 > .1), ("rose 30%+", r.m5 > .26), ("cap<100m", r.mc < 1e8), ("100-300m", r.mc.between(1e8, 3e8)), ("300m-1bn", r.mc.between(3e8, 1e9)), ("1-2bn", r.mc > 1e9), ("up in half a year", r.m126 > 0)): line(r[m], "  " + nm, hs)
        print("x63 by year", (100 * r.groupby("y").x63.mean()).round(0).to_dict(), r.groupby("y").size().to_dict())
