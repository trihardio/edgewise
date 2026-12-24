"""Is the worst day of claim 1 real? Which names, what prices, and does the exit change still help on daily marks."""
import warnings; warnings.filterwarnings("ignore")
import c1_snapback as A
from panel import *
rd = lambda f: pd.read_csv(Path(__file__).parent/f, parse_dates=["date"]).set_index("date").ret
r, p = rd("returns_weekend_snapback_new_exits_rebuilt.csv"), rd("data/c9_paper.csv"); lab = pd.read_csv(ROOT/"round22/wildcard/returns_weekend_snapback_paper_new_exits.csv", parse_dates=["date"]).set_index("date").ret
print("worst days new", (100*r.nsmallest(4)).round(2).to_dict(), "| paper", (100*p.nsmallest(4)).round(2).to_dict())
for nm, f in (("day", lambda x: x), ("week", lambda x: (1+x).resample("W-TUE").prod()-1)):
    a, b = f(r), f(p); k = (a != 0) | (b != 0); a, b = a[k], b[k]; d = a/a.std()-b/b.std(); print("by", nm, "equal swings t", round(d.mean()/d.std()*len(d)**.5, 2), "raw t", round((a-b).mean()/(a-b).std()*len(d)**.5, 2), "n", len(d), "corr", round(a.corr(b), 3))
d0 = r.idxmin(); ix = A.ix; T = A.entries(delay=1); s = [s for s in A.sat if ix[s] <= pd.Timestamp(d0, tz="UTC")][-1]; g = T[T.s0 == s].copy(); a, b = ix.get_loc(pd.Timestamp(d0, tz="UTC")), ix.get_loc(pd.Timestamp(d0, tz="UTC")+pd.Timedelta(hours=23))
print("weekend", ix[s], "day", d0.date(), "| trades", len(g), "long", int((g.side > 0).sum()), "short", int((g.side < 0).sum()))
i0 = np.maximum(g.i, a); p0 = np.where(g.i >= a, g.p, A.OF[a, g.j]); g["d"] = 100*g.side*(A.OF[b, g.j]-p0)/g.p/100; g["sym"] = [A.syms[j] for j in g.j]; z = g.groupby("sym").agg(d=("d", "sum"), n=("d", "size"), side=("side", "first")).sort_values("d"); print("points of the account by name:", z.head(10).round(2).to_dict("index")); print("sum", round(z.d.sum(), 2))
for q in z.index[:3]:
    j = A.syms.index(q); print(q, "o", [(ix[i].strftime("%d %H"), round(A.O[i, j], 3), round(A.Q[i, j]/1e3)) for i in range(a, min(s+54, len(ix)), 3)])
print("fall inside the weekend of the lab's file on that date:", round(100*lab.reindex(pd.date_range(d0, periods=3)).fillna(0).sum(), 2), "% booked Saturday to Tuesday")
