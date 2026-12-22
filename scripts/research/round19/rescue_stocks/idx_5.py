"""What carries the pooled 'bad rules' book: same exits/slots/rank fed by (a) the rules, (b) random stocks in the same trend state on random days, (c) each family alone; costs x2, 5 bn floor, slot order."""
from idx_book import *
B = Book(); F, f, Z = B.q["F"], B.fam, B.Z; g = lambda *n: np.any([F[f.index(x)] for x in n], 0); ev = B.ev
bad = g(*[x for x in f if x not in ("52w", "rl")]); cfg = ("t250ma100", 10, "resmom", "bull")
c = pd.DataFrame(Z["Cf"]); m50, m200 = c.rolling(50).mean().to_numpy(), c.rolling(200).mean().to_numpy(); tr = (Z["Cf"] > m50) & (m50 > m200) & (Z["Cf"] / c.shift(252).to_numpy() > 1.25); trend = tr[ev[:, 0], ev[:, 1]]
def show(n, r): r = r["2005":]; s = st(r); a, b, d = (st(r[x:y])["cagr"] for x, y in (("2005", "2014"), ("2015", "2019"), ("2020", "2026"))); print(f"{n:34s} {s['cagr']:5.1f}% sh {s['sh']:.2f} dd {s['dd']:.0f} | 05-14 {a:.0f} 15-19 {b:.0f} 20-26 {d:.0f}")
print(cfg, "bad signals", bad.sum(), "in trend state", round(trend[bad].mean(), 2))
show("bad rules", B.run(bad, *cfg)); show("bad rules, costs x2", B.run(bad, *cfg, k=2)); show("bad rules, costs x3", B.run(bad, *cfg, k=3)); show("bad rules, floor 5 bn", B.run(bad, *cfg, minval=5e9)); show("bad rules, floor 10 bn", B.run(bad, *cfg, minval=1e10)); show("bad rules, account Rp 5 bn", B.run(bad, *cfg, cap=5e9))
for s in range(3): show(f"bad rules, random slot order {s}", B.run(bad, cfg[0], cfg[1], "rand", cfg[3], seed=s))
show("random stock+day", B.run(B.q["rnd"], *cfg)); show("random in same trend state", B.run(B.q["rnd"] & trend, *cfg))
for x in f: show("only " + x, B.run(g(x), *cfg))
show("all but pdh, bad", B.run(g("calm", "elliott", "turtle", "squeeze", "gapdn", "harm"), *cfg))
