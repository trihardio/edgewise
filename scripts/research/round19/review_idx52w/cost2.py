import re, pathlib
src = (pathlib.Path(__file__).parent / "compare.py").read_text().split("O, V = P")[0]; src = re.sub(r"for y in range\(2011, 2027\):\n.*\n", "", src); exec(src)
r2, T2 = go("lab x2", k=2.); tr = []; q = m.run(cost=2., trades=tr); print("mine x2", *(float(x) for x in m.stat(q).values()), len(tr), *m.years(q).values())
c = (1 + r2).cumprod(); g = (1 + q).cumprod(); print("lab worst", (c / c.cummax()).idxmin(), "mine worst", (g / g.cummax()).idxmin(), g.idxmax(), g[:(g / g.cummax()).idxmin()].idxmax())
t = pd.DataFrame(tr, columns="i o n r pnl w".split()); t = t[(t.o >= "2013-06") & (t.o < "2016-06")]; print(t.sort_values("r").head(14).round(3).to_string())
t["q"] = [m.PX[list(m.days).index(i), list(m.names).index(n)] for i, n in zip(t.i, t.n)]; print(t.q.describe().round(0).to_dict())
