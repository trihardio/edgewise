from grid3 import *
n = sys.argv[1]; k, q, g, fl, e, z = n.split("|"); gate, ge = GT[g]; sg = up & (KEY[k] >= float(q)) & (F["hi"] >= .95) & gate[:, None] & FL[fl]
eq, T, inv = sim(P, F, sg, a, b, key=KEY[k], full=True, entry="open", gate=gate, gate_exit=ge, T=None, **EX[e], **SZ[z]); r = eq.pct_change().fillna(0); show = lambda x: np.round(met(x), 2)
T["sym"] = F["cols"][T.j]; T["d"] = idx[a + T["in"] - a]; T["x"] = idx[T.out]; T["ret"] = 100 * (T.got / T.paid - 1); T["y"] = T.d.dt.year
print(show(r), years(r)); print(T.sort_values("pnl").tail(12)[["sym", "d", "x", "ret", "pnl", "why"]].round(2).to_string(index=False)); print(T.sort_values("pnl").head(5)[["sym", "d", "x", "ret", "pnl", "why"]].round(2).to_string(index=False))
print(T.why.value_counts().to_dict(), "best 10 days", r.nlargest(10).round(3).to_dict())
for k2 in (1, 2, 3): eq2 = sim(P, F, sg, a, b, key=KEY[k], entry="open", gate=gate, gate_exit=ge, T=None, k=k2, **EX[e], **SZ[z])[0]; print("cost x", k2, show(eq2.pct_change()))
print("liq of trades, median v20 bn", (F["v20"][T.s, T.j] / 1e9).round(1)[:0], np.percentile(F["v20"][T.s, T.j] / 1e9, [10, 25, 50, 75, 90]).round(1), "price", np.percentile(P["R"][T.s, T.j], [10, 25, 50, 75, 90]))
