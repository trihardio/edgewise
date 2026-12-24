"""Repaired numbers: Yahoo's opens of 2013-24 (copies of the last close on about half of the days) replaced by the day's average price, for voters and account; exchange opens (2025 on) and the 2011-12 fills at the close kept. Also: 1% band against the chosen band."""
import runpy
from vb import *
sys.argv = ["r2.py", "new", "new_refit", "none"]; G = runpy.run_path(str(ME / "r2.py")); t, gap, i0 = G["t"], G["gap"], G["i0"]
src = np.asarray(t.src); bad = np.isin(src, (1, 3, 4)) & (t.yr >= 2013)[:, None] & (t.a["tr"] > 0) & np.isfinite(t.vw); O0 = t.a["O"].copy()
print("share of liquid stock-days with a replaced open:", {int(Y): round(float(bad[(t.yr == Y)[:, None] & t.pool].mean()), 2) for Y in (2012, 2013, 2019, 2020, 2024, 2025, 2026)})
def save(n, r): pd.DataFrame(dict(date=t.days[i0].date, ret=r[i0].round(8))).to_csv(ME / n, index=False)
for n in ("as claimed", "repaired"):
    if n == "repaired": t.a["O"][:] = np.where(bad, t.vw, O0)
    print("=====", n)
    for cx in (1., 2.):
        B = Book(t, cx=cx); Wn = B.target(True); R, b, ch = bandrun(t, Wn, cx=cx); q = t.account(Wn, b, cx=cx); o = t.account(Book(t, offs=[0], cx=cx).target(False), .01, cx=cx); one = t.account(Wn, .01, cx=cx); f = f" at {cx:.0f}x costs"; show("Vote Book sooner, band chosen" + f, q, t); show("Vote Book sooner, 1% band" + f, one, t); show("old live book" + f, o, t); print("   chosen band v old:", gap(q["ret"], o["ret"])); print("   1% band v old:", gap(one["ret"], o["ret"]))
        PL = np.zeros((t.T, t.N)); on = np.ones(t.T, "uint8"); r = [t.voter(1, (1, 3, 4, 0), off=k, W=PL, on=on, w=.2, sized=0, cx=cx) for k in range(5)]; m = t.account(PL, .02, rate=0 * t.rate, cmax=1 / 3 + 1e-9, cx=cx); show("Neural Three five in one" + f, m, t); z = [core.stat(x, t.days) for x in r]; g = [gap(m["ret"], x) for x in r]
        print(f"   mean weekday {np.mean([a['cagr'] for a in z]):.1f} Sh {np.mean([a['sharpe'] for a in z]):.2f} fall {np.mean([a['dd'] for a in z]):.0f}; five in one against each:", " | ".join(x.split("dSh ")[1].split(", no gain")[0] for x in g))
        if n == "repaired" and cx == 1:
            save("returns_repaired_vote_book_sooner.csv", q["ret"]); save("returns_repaired_neural_three_five_days.csv", m["ret"]); show("idle money earns nothing: Vote Book sooner", t.account(Wn, b, rate=0 * t.rate), t, y=False)
            for a, x in (("Vote", q["ret"]), ("Three", m["ret"])): d = pd.Series(x, t.days)[i0]; h = lambda f: 100 * ((1 + d).groupby(d.index.to_period(f)).prod() > 1).mean(); print(a, f"green days {100 * (d[d != 0] > 0).mean():.0f} weeks {h('W'):.0f} months {h('M'):.0f}, worst day {100 * d.min():.1f}")
