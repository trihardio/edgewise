from r2 import *
nd = np.zeros(T); o = {}
f = lambda r, F: round(100 * float((pd.Series(r[A16:ZZ], DT[A16:ZZ]).add(1).resample(F).prod().sub(1) > 0).mean())) if F else round(100 * (r[A16:ZZ] > 0).mean())
for nm, a, c, k in (("1x", (dk, en), 1., {}), ("2x", (dk2, en2), 2., {}), ("small 100%", (dk, en), 1., dict(small=1.)), ("table costs", (dk, en), 1., dict(auc=None)), ("table 2x", (dk2, en2), 2., dict(auc=None))):
    r0, _, _ = account(t, d, sc, ch, *a, nd, S=0., cost=c, **k); r, ov, I = account(t, d, sc, ch, *a, nd, cost=c, **k); show("no day half, no overlay " + nm, r0); show("no day half, overlay " + nm, r, ov, I); o[nm] = r; o[nm + "0"] = r0; o[nm + "ov"] = ov; o[nm + "room"] = I["room"]
    if nm == "1x":
        print("green day/week/month", [f(r, F) for F in (None, "W-FRI", "ME")], "without", [f(r0, F) for F in (None, "W-FRI", "ME")], "overlay", [f(ov, F) for F in (None, "W-FRI", "ME")], "worst overlay day %.2f" % (100 * ov.min()))
        q = pd.DataFrame(I["trades"], columns=["i", "v", "b", "s", "r", "usd"]).drop_duplicates(["i", "s"]); q["x"] = q.r - np.expm1(LI[q.s + 1] - LI[q.b + 1]); q["kind"] = t.kind.to_numpy()[q.i]; q["j"] = t.j.to_numpy()[q.i]; q.to_parquet(ME / "data/trades.parquet"); s = np.sort(q.x)[::-1]
        print("trades", len(q), "buy days", q.b.nunique(), "names", q.j.nunique(), "win %.2f mean %.3f median %.3f | over IWM mean %.3f median %.3f top30 share %.2f" % ((q.r > 0).mean(), q.r.mean(), q.r.median(), q.x.mean(), q.x.median(), s[:30].sum() / s.sum()), q.groupby("kind").x.agg(["size", "mean"]).round(3).to_dict("index")); print({int(y): round(g.x.mean(), 3) for y, g in q.groupby(yr[q.b])})
np.savez(ME / "data/r3.npz", **{k.replace(" ", "_").replace("%", ""): v for k, v in o.items()})
