"""4. The plan after the cut for luck, and 8,000 three-year paths of my own for each account: the lab's figures, my corrections, harder cases, colours of days, weeks and months."""
from own import *
R = panel(); T = plan(R, SIX); lab = pd.read_csv(R22 / "portfolio/books.csv", index_col=0); T["lab"] = lab.plan.reindex(T.index); print((100 * T[["mean", "vol", "a", "b", "plan", "lab"]]).round(1).assign(years=T.years.round(1)).to_string())
show = lambda o: {k: v for k, v in o.items() if k in ("yr", "lo", "hi", "fall", "bad", "half", "halfstart", "down")}; three = lambda o: (o["yr"], o["bad"], o["half"])
Z = R.copy(); Z["fresh_d"] = drag(Z.fresh_d, 23.6); Z["engineA"] = Z.engineA - .004 / 365; TC = plan(Z, SIX); print("corrected plans (Filing Drift as three ordinary fits with paid evening-out, Engine A paid)", (100 * TC.plan).round(1).to_dict())
best = {n: (1 + Z.loc["2022":END, n].dropna()).groupby(lambda d: d.year).prod().idxmax() for n in SIX}; TB = TC.copy()
for n in SIX: q = Z[[n]].copy(); q.loc[q.index.year == best[n], n] = np.nan; r = q[n].dropna(); TB.loc[n, "plan"] = min(TC.plan[n], plan(pd.DataFrame({n: r.to_numpy()}, pd.date_range(END - pd.Timedelta(days=len(r[:END]) - 1), periods=len(r))), [n], since="2023").plan[n])
print("plan without each book's best year since 2022", best, (100 * TB.plan).round(1).to_dict())
X2 = panel(True); cost = pd.Series({n: (np.log1p(R[n][:END].dropna()).mean() - np.log1p(X2[n][:END].dropna()).mean()) * 365 for n in SIX}); print("double costs take a year", (100 * cost).round(1).to_dict())
def cut(t, **k): t = t.copy(); [t.__setitem__("plan", t.plan.where(t.index != n, v)) for n, v in k.items()]; return t
for a, (cap, fc, fu) in ACC.items():
    w, m = weights(R, 2027, SIX, cap, fc, fu); f = lambda t=TC, **k: forward(Z, w, m, t, fu, **k)
    print(f"\n== {a}\n   lab's books and plan, my paths", show(forward(R, w, m, T, fu)), "\n   CORRECTED", show(f(colour=False)), "\n   seeds", [three(f(seed=s)) for s in (2, 3)])
    c = f(colour=True); print("   colours, corrected plan", {k: v for k, v in c.items() if k[:2] in ("g_", "ru", "wd", "wm")}); c2 = f(cut(TC, **(TC.plan - cost).to_dict()), colour=True); print("   at 2x costs", show(c2), {k: v for k, v in c2.items() if k[:2] == "g_"})
    print("   half the edge", three(f(edge="half")), "| crash every 5 years", three(f(crash=.2)), "| every crash hits stocks", three(f(joint=1.)), "| and IDX and US lose 10% more that day", three(f(joint=1., contagion=.1)), "| coins lose 1.5 times as much", three(f(loss=1.5)), "| exchange fails 3% a year", three(f(fail=.03)))
    print("   all errors in the means move together (.8 across places)", three(f(across=.8, twin=.9)), "| Flow Book earns nothing", three(f(cut(TC, flowc=0.))), "| Filing Drift earns cash", three(f(cut(TC, fresh_d=.04))), "| Flow Book cut like the others (h .5)", three(f(plan(Z, SIX, HIND | dict(flowc=.5)))), "| each book without its best year", three(f(TB)), "| blocks of 126 days", three(f(L=126)), flush=True)
    print("   crash day takes, % of the account", round(-100 * m["cr"] * min(1, sum(w[q] * LOSS[q] for q in LOSS) / m["cr"]), 1), "| coin positions per coin dollar", round(sum(w[q] * GROSS[q] for q in GROSS) / m["cr"], 2), "| US borrowed or shorted beyond its money, before the hedge", round(float(w[["engineA", "fresh_d"]].sum() / m["us"]), 2))
