from core import *
sh = lambda x, a="2021-01-01": tuple(float(stats(x, a)[k]) for k in ("cagr", "sh", "dd")); yr = lambda x: [round(float(v), 1) for v in stats(x)["yrs"].values()]
I = [q - 1 for q in QS if DAYS[q] >= pd.Timestamp("2021-01-01")]; lab = [(i, list(score(i, "val+mom" if DAYS[i] < pd.Timestamp("2021-12-01") else "fib+mom").index)) for i in I]; CL = P["close"].where(TR)
def wo(r): c = (1 + r["2021":]).groupby(r["2021":].index.year).prod(); b = c.idxmax(); return int(b), round(float((c.drop(b).prod() ** .2 - 1) * 100), 1)
for nm, px, fl in (("true day average", None, "vwap"), ("closing price", CL, "close")):
    for c in (1, 2): r, t = run(lab, fill=fl, px=px, cost=c); print(nm, f"cost {c}x", sh(r), yr(r), "without best", wo(r), "quarters lost", int((t.groupby("dec").pnl.sum() < 0).sum()))
r, t = run(lab); r["2021":].rename("ret").rename_axis("date").to_csv(D.parent / "returns_quarter_opener_rebuilt.csv"); print("days invested", round(float((r["2021":] != 0).mean()), 2), "median", round(t.ret.median() * 100, 2), "win", round((t.ret > 0).mean() * 100))
print("claimed picks, whole book late by", {d: sh(run(lab, delay=d)[0]) for d in (1, 2, 3)})
print("fixed rule, ranking and window moved by", {k: sh(run([(i + k, list(score(i + k).index)) for i in I if i + k >= 240])[0]) for k in (-3, -2, -1, 0, 1, 2, 3)})
v = r["2021":]; print("total", round(float((1 + v).prod()), 3), "days", len(v))
