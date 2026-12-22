from ix_plan_roll import *
v = (.05, False, 60, .25, 20); r, t = run(q, v); f = m["fac"]; raw = m["close"]; op = m["open"]
t["raw_in"] = [op[c].loc[a] for c, a in zip(t.code, t["in"])]; t["raw_out"] = [op[c].loc[a] for c, a in zip(t.code, t.out)]
t["facs"] = [" ".join(f"{d:%m%d}:{z:.3f}" for d, z in f[c].loc[a:b].items() if z != 1 and d != a) for c, a, b in zip(t.code, t["in"], t.out)]; t["raw_ret"] = t.raw_out / t.raw_in - 1
print("trades", len(t), "with a reference-price change", (t.facs != "").sum()); print(t.sort_values("ret").tail(14).assign(ret=lambda d: d.ret.round(2), raw_ret=lambda d: d.raw_ret.round(2)).to_csv(index=False, sep=" ")); print(t[t.facs != ""][["code", "in", "ret", "raw_ret", "facs"]].round(2).to_csv(index=False, sep=" "))
e = t.ret.sort_values(); print("mean %.3f, without best 5 %.3f, without best 10 %.3f, median %.3f, win %.2f" % (e.mean(), e[:-5].mean(), e[:-10].mean(), e.median(), (e > 0).mean()))
print("all reference jumps per year", (f != 1).sum(axis=1).groupby(f.index.year).sum().to_dict())
print(t.groupby(t["in"].dt.to_period("Q")).ret.agg(["mean", "count"]).round(2).T.to_csv(sep=" "))
