from lib import *
a, ta, ia = run(event(), full=True, start="2023-07-01"); b, tb, ib = run(event(), cap=1e9, full=True, start="2023-07-01")
print((a - b).abs().max(), st(a), st(b), len(ta), len(tb), ia.inv.mean(), ib.inv.mean()); print(ta.groupby("s").ret.agg(["count", "mean", "median"]).round(3).to_string())
x = ta.sort_values("pnl", ascending=False).head(8); print([(str(COLS[int(j)]), str(IDX[int(i)].date()), int(s), round(p, 3), round(q, 2)) for j, i, s, p, q in x[["j", "tin", "s", "pnl", "ret"]].to_numpy()])
# when do the books fall, and do they fall together?
B = {"L": run([leaders()]), "N": run([neural()]), "N3": run([neural("netsm", 3, 4., -1.)]), "T": run([trend("mom")]), "E": a}
for n, r in B.items():
    e = (1 + r).cumprod(); d = e / e.cummax() - 1; w = []
    for _ in range(4):
        t = d.idxmin(); s = e[:t].idxmax(); u = e[t:][e[t:] >= e[s]]; u = u.index[0] if len(u) else e.index[-1]; w.append(f"{s.date()}>{t.date()} {100 * d[t]:.0f}%"); d = d.drop(d[s:u].index)
    print(n, w)
