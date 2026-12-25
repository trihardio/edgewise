from sim import *
import sys
a = pd.read_parquet(ME / "data/tr_w.parquet"); print("trades", len(a), "days", a.k.nunique(), "companies", a.j.nunique()); a["yr"] = days[a.k].astype("datetime64[Y]").astype(int) + 1970; a["c"] = a.ret * a["size"]
mo = days[a.k].astype("datetime64[M]").astype(int)
def t_(x, m): mu = x.mean(); g = pd.Series(x - mu).groupby(m).sum(); return f"{100*mu:.1f}% (t {mu/(np.sqrt((g**2).sum())/len(x)):.1f}, n {len(x)})"
for nm, m in (("all", a.ret > -9), ("A", a.part == "A"), ("B", a.part == "B"), ("2011-18", a.yr < 2019), ("2019-26", a.yr >= 2019), ("A 2011-18", (a.part == "A") & (a.yr < 2019)), ("A 2019-26", (a.part == "A") & (a.yr >= 2019)), ("fee<10%", a.fee < .1), ("fee 10-25", a.fee.between(.1, .25)), ("fee 25-50", a.fee >= .25), ("Yahoo", SRC[a.j] == 1), ("snapshot dead", SRC[a.j] == 0), ("cap<100m", a.mc < 1e8), ("100-300", a.mc.between(1e8, 3e8)), ("300-2000", a.mc >= 3e8), ("$1-3 at opening", a.op < 3)): print(f"{nm:18s}", t_(a.ret[m].values, mo[m]))
s = a.sort_values("c", ascending=False); print("share of profit from best 10/25:", round(s.c[:10].sum() / a.c.sum(), 2), round(s.c[:25].sum() / a.c.sum(), 2)); x = a.drop(s.index[:10]); 
show("without the 10 best trades", run(x.drop(columns=["ret", "short", "out"]))); show("without 10 best and 10 worst", run(a.drop(s.index[:10]).drop(s.index[-10:]).drop(columns=["ret", "short", "out"])))
s["sym"] = YS[s.j]; s["d"] = days[s.k]; print(s[["sym", "d", "part", "p0", "gap", "oc", "op", "ret", "size"]].iloc[np.r_[0:12, -10:0]].round(3).to_string())
# deaths inside the hold: what an 'unexplained end' would add if booked as a 50% gain for the short
dd = a[(LS[a.j] < a.k + 21) & (LS[a.j] < T - 1)]; print("ended inside the hold", len(dd), "unexplained", (END[dd.j] == 2).sum()); print(pd.DataFrame(dict(cik=ciks[dd.j], sym=YS[dd.j], d=days[dd.k], last=days[LS[dd.j]], end=END[dd.j], ret=dd.ret.round(2))).to_string())
