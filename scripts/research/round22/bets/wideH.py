"""Test H, frozen: is YES too dear in "above X" ladders of published numbers? wideH.py"""
from lib import *
W = D / "data/wide"; L = pd.read_parquet(W / "list.parquet").drop_duplicates("t"); L = L[L.st.isin(["greater", "greater_or_equal"]) & L.r.isin(["yes", "no"]) & (L.vol > 0)]; n0 = len(L)
same = L.groupby("e").close.transform("nunique") == 1; many = L.groupby("e").t.transform("size") > 1; out = L.s.str.contains("GASD|GASW|GASM|DIESEL|JOBLESS|TSAW|TRUEV"); L = L[same & many & ~out].copy(); print("markets", n0, "kept", len(L), "events", L.e.nunique(), "series", L.s.nunique(), L.groupby("cat").e.nunique().to_dict(), "yes", round((L.r == "yes").mean(), 3))
q = pd.read_parquet(W / "q.parquet").drop_duplicates(["t", "ts"]).merge(L, on="t"); q["h"] = ((q.close - q.ts) / 3600).round().astype(int); q["yes"] = (q.r == "yes") * 1.; q["c"] = pd.to_datetime(q.close, unit="s"); q["mid"] = (q.bid + q.ask) / 2; q["sp"] = q.ask - q.bid; q["day"] = q.c.dt.date
def ct(p, d): g = p.groupby(d).agg(["sum", "size"]); m = p.mean(); e = g["sum"] - m * g["size"]; return f"{100 * m:+.1f}c (t {p.sum() / np.sqrt((e ** 2).sum()):+.1f}, n {len(p)}, days {len(g)})"
for h in (24, 12, 6, 3):
    z = q[(q.h == h) & (q.bid > 0) & (q.ask < 1) & (q.sp <= .1 + 1e-6)].copy(); f = z[z.mid.between(.2, .8)]; print(f"== {h} h before: rows {len(z)} events {z.e.nunique()} spread {100 * z.sp.mean():.1f}c")
    no, ye = f.bid - f.yes - fee(f.bid), f.yes - f.ask - fee(f.ask); print("  H1 NO at 1-bid, middle .2-.8:", ct(no, f.day), "| YES:", ct(ye, f.day), "| miss of the middle:", ct(f.yes - f.mid, f.day), "| one vote an event:", ct(no.groupby(f.e).mean(), f.groupby("e").day.first()))
    print("  by category NO:", {c: ct(no[g.index], g.day) for c, g in f.groupby("cat") if len(g) > 30})
    b = pd.cut(z.mid, [0, .05, .1, .2, .35, .5, .65, .8, .9, .95, 1]); print("  yes minus middle, c:", (100 * (z.yes - z.mid)).groupby(b, observed=True).agg(["mean", "size"]).round(1).T.to_dict("list"))
    z["lm"] = lg(z.mid); z["w"] = z.c.dt.to_period("W-SUN").dt.start_time; z["X"] = np.nan
    for w in sorted(z.w.unique())[2:]: tr = z[z.w < w]; te = z.index[z.w == w]; v = logit.fit(tr[["lm"]], tr.yes, 1.); z.loc[te, "X"] = logit.prob(v, z.loc[te, ["lm"]])
    y = z.dropna(subset=["X"]); a, d = y.X - y.ask - fee(y.ask) > .02, y.bid - y.X - fee(y.bid) > .02; p = pd.concat([(y.yes - y.ask - fee(y.ask))[a], (y.bid - y.yes - fee(y.bid))[d]]); print("  H2 recalibrated, weights", np.round(v, 2), ct(p, y.day[p.index]) if len(p) > 5 else len(p), "yes", int(a.sum()), "no", int(d.sum()))
print(q[(q.h == 12) & q.mid.between(.2, .8)].groupby("s").agg(ev=("e", "nunique"), n=("t", "size"), miss=("yes", "mean"), mid=("mid", "mean")).sort_values("n", ascending=False).head(15).round(2).T.to_string())
