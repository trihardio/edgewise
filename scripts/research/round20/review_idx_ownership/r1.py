from core import *
I = [q - 1 for q in QS if DAYS[q] >= pd.Timestamp("2021-01-01")]
print(len(I), [str(DAYS[i].date()) for i in I[:2]], str(DAYS[I[-1]].date()), "listed ok", YD.iloc[-1].notna().mean())
for kind in ("fib+mom", "val+mom", "mom", "fib"):
    S = [(i, list(score(i, kind).index)) for i in I]
    for sub in (False, True):
        r, t = run(S, subst=sub); print(kind, "subst" if sub else "cash", stats(r), "trades", len(t), "med", round(t.ret.median() * 100, 2), "mean", round(t.ret.mean() * 100, 2), "win", round((t.ret > 0).mean() * 100))
mix = [(i, list(score(i, "val+mom" if DAYS[i] < pd.Timestamp("2021-12-01") else "fib+mom").index)) for i in I]
for sub in (False, True):
    for lk in (UPL, UPC):
        r, t = run(mix, subst=sub, lock=lk); print("CHAIN", sub, lk is UPL, stats(r), len(t))
r, t = run(mix); r[r.index >= "2021"].rename("ret").to_csv(D.parent / "rebuild_day_average.csv"); t.to_csv(D / "trades.csv")
for c in (0, 2): print("cost x", c, stats(run(mix, cost=c)[0]))
q = t.groupby("dec").pnl.sum() * 100; print(q.round(1).to_dict())
print("n per quarter universe", [len(score(i, "fib+mom")) for i in I])
