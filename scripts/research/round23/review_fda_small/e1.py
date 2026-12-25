"""Raw data checks: Yahoo file against the panel, nominal price against SEC prints, real borrow list, clock cut-offs, overlay on the plans, luck."""
from sim import *
g = pd.read_parquet(ME / "data/evA.parquet"); g = g[g.clean]; tr = pd.read_parquet(ME / "data/tr_w.parquet")
# 1 raw Yahoo
c = duckdb.connect(); c.execute("set memory_limit='600MB'; set threads=2"); y = g[(SRC[g.j] == 1)].copy(); y["sym"] = YS[y.j]; syms = pd.DataFrame({"sym": np.unique(y.sym)}); c.register("s", syms)
h = c.execute(f"select sym,d,o,c,v from '{F}/yh.parquet' join s using(sym) where d>='2009-12-01' order by sym,d").df(); h["i"] = np.searchsorted(days, h.d.values.astype("datetime64[D]")); h = h.drop_duplicates(["sym", "i"]); h["pc"] = h.groupby("sym").c.shift(1); h["pi"] = h.groupby("sym").i.shift(1)
y = y.merge(h[["sym", "i", "o", "c", "pc", "pi", "v"]], left_on=["sym", "k"], right_on=["sym", "i"], how="left"); y["gr"] = y.o / y.pc - 1; y["ocr"] = y.o / y.c
m = (y.p0 >= 1) & y.mc.between(2e7, 2e9) & (y.dv >= 3e5); a, b = m & (y.gr <= -.1), m & (y.gap <= -.1); print("raw gap<=-10%:", a.sum(), "panel:", b.sum(), "both", (a & b).sum()); print("raw only", (a & ~b).sum()); print(y[a & ~b][["sym", "k", "p0", "gap", "gr", "oc", "ocr", "v"]].head(8).round(3).to_string()); print("panel only"); print(y[b & ~a][["sym", "k", "p0", "gap", "gr", "oc", "ocr", "v"]].head(8).round(3).to_string()); q = y[a & b]; print("open/close differs", ((q.oc - q.ocr).abs() > .005).sum(), "zero volume that day", (q.v == 0).sum(), "open equals close", (q.o == q.c).sum())
# 2 nominal price against the SEC's fails prints
t = tr[SRC[tr.j] == 1].copy(); t["sym"] = YS[t.j]; t["d0"] = days[t.k - 1]; c.register("t", t[["sym", "d0", "j", "k", "p0"]]); f = c.execute(f"select t.j,t.k,t.p0,median(f.p) pf from t join '{F}/ftd.parquet' f on f.sym=t.sym and f.s between t.d0 - interval 4 day and t.d0 group by 1,2,3").df(); r = f.p0 / f.pf; print("nominal price check: compared", len(f), "of", len(t), "more than 40% apart", ((r > 1.4) | (r < .7)).sum()); w = f[(r > 1.4) | (r < .7)]; print(w.assign(sym=YS[w.j]).round(2).head(12).to_string()); 
x = tr.merge(w[["j", "k"]], on=["j", "k"], how="left", indicator=True); show("without wrong nominal prices", run(tr[(x._merge == "left_only").values].drop(columns=["ret", "short", "out"])))
# 3 borrow list
b = pd.read_csv(U / "borrow/usa_2026-12-23.txt", sep="|", skiprows=1, dtype=str); b.columns = [z.strip("#") for z in b.columns]; print(list(b.columns)[:9]); b = b.drop_duplicates("SYM").set_index("SYM")
for lo in ("2026-06-15", "2025-12-23", "2024-12-23"):
    u = tr[tr.k >= np.searchsorted(days, np.datetime64(lo))]; s = pd.Series(YS[u.j]); on = s.isin(b.index); fr = pd.to_numeric(b.FEERATE.reindex(s[on]), errors="coerce"); av = b.AVAILABLE.reindex(s[on]).str.replace(">", "").astype(float); print(lo, "trades", len(s), "on the list", int(on.sum()), "fee median/mean/share over 10%/over 50%", fr.median(), round(fr.mean(), 1), round((fr > 10).mean(), 2), round((fr > 50).mean(), 2), "under 20,000 shares", round((av < 2e4).mean(), 2), "model then", round(100 * u.fee.mean(), 1))
# 4 clock
base = tr.drop(columns=["ret", "short", "out"]); mi = pd.to_datetime(base.et).dt.hour * 60 + pd.to_datetime(base.et).dt.minute; print("accepted after 9:00:", ((mi >= 540) & (mi < 565)).sum(), "after 8:00", ((mi >= 480) & (mi < 565)).sum()); show("only accepted before 9:00", run(base[~((mi >= 540) & (mi < 565))])); show("only accepted before 8:00", run(base[~((mi >= 480) & (mi < 565))]))
show("no fee at all", run(base, feemult=0)); show("fee x3", run(base, feemult=3)); show("1x cost, no half-spread", run(base, mult=.2))
show("model fee under 10% only", run(base[base.fee < .1])); show("cap $20-300m only", run(base[base.mc < 3e8]))
# 5 luck: same count a year of clean 8-K mornings with a small gap
rng = np.random.default_rng(3); qm = g[(g.p0 >= 1) & g.mc.between(2e7, 2e9) & (g.dv >= 3e5) & (g.fee <= .5) & (g.gap.abs() < .05)]; yq = days[qm.k].astype("datetime64[Y]").astype(int); yb = pd.Series(days[base.k].astype("datetime64[Y]").astype(int)).value_counts(); o = []
for z_ in range(15):
    s = pd.concat([qm[yq == u].sample(min(n, (yq == u).sum()), random_state=int(rng.integers(1e9))) for u, n in yb.items()]); s["size"] = rng.permutation(np.resize(base["size"].values, len(s))); rr = run(s); o.append(stat(rr[0], rr[2])["cagr"])
print("random quiet mornings", np.round([np.mean(o), np.max(o)], 1))
