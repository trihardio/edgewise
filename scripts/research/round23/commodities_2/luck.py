"""Luck, start days and taxes for China leads the West. Everything with holidays counted on both sides."""
from lead import *
ch, r, cost, fx, w = data(); o11 = list(OLD11.values()); al = o11 + list(METALS.values()); rng = np.random.default_rng(23)
farm = ["SOYBEAN", "SOYMEAL", "SOYOIL", "CORN", "COTTON2", "SUGAR11"]
VAT = [("2017-04-19", "2017-04-28"), ("2018-03-28", "2018-04-10"), ("2019-03-05", "2019-03-15"), ("2019-03-29", "2019-04-04")]
TAR = [("2018-03-22", "2018-04-10"), ("2018-06-15", "2018-07-10"), ("2018-12-01", "2018-12-10"), ("2019-05-06", "2019-05-15"), ("2019-08-01", "2019-08-30"), ("2025-02-01", "2025-03-10"), ("2025-04-02", "2025-04-15"), ("2025-05-12", "2025-05-14")]
def untaxed(cols):
    """China's move set equal to the West's on days when a tax or tariff moved only one side, so the spread skips them."""
    x = ch[cols].sub(fx, axis=0)
    for a, b in VAT: x.loc[a:b] = r[cols].loc[a:b]
    for a, b in TAR: k = [c for c in farm if c in cols]; x.loc[a:b, k] = r[k].loc[a:b]
    if "COPPER" in cols: x.loc["2025-02-25":"2025-08-01", "COPPER"] = r.COPPER["2025-02-25":"2025-08-01"]
    return x
head()
for g, k in (("11", o11), ("16", al)):
    f = score(ch[k], r, fx=fx); fu = score(untaxed(k), r)
    for nm, q in (("yuan off", f), ("yuan, VAT and tariffs off", fu)): W, y, y2 = book(q, r, cost); show(f"{g} {nm}", y, y2); log("luck", f"{g} {nm}", y, y2)
    L = [score(untaxed(k), r, n) for n in (21, 42, 63, 84, 126, 189, 252)]; W, y, y2 = book(sum(x.fillna(0) for x in L) / len(L), r, cost); show(f"{g} all seven look-backs in one account", y, y2); log("luck", f"{g} seven look-backs", y, y2)
    # every start day: weights set once every N days, no smoothing
    v = size(f, r[f.columns], smooth=1); ix = np.arange(len(v))
    for N in (5, 10, 21, 63):
        o = [run(v.where(pd.Series(ix % N == s, v.index), np.nan).ffill().fillna(0), r, cost) for s in range(N)]; s18, s06 = [sr(y["2018":]) for y in o], [sr(live(y)[:"2017"]) for y in o]
        print(f"   every {N:2d} days, all {N} start days: since 2018 mean {np.mean(s18):.2f} worst {min(s18):.2f} best {max(s18):.2f} | 2006-17 mean {np.mean(s06):.2f} worst {min(s06):.2f} best {max(s06):.2f}")
    real = {a: sr(run(size(f, r[k]), r, cost)[a:b]) for a, b in (("2018", "2026"), ("2006", "2026"))}; gr = {a: [] for a in real}; late = {a: [] for a in real}
    for i in range(300):
        p = rng.permutation(len(k)); g_ = pd.DataFrame(f.to_numpy()[:, p], f.index, f.columns).where(r[k].notna()); y = run(size(g_, r[k]), r, cost); d = int(rng.integers(120, 1500)); y2 = run(size(f.shift(d), r[k]), r, cost)
        for a in real: gr[a].append(sr(y[a:])); late[a].append(sr(y2[a:]))
    for a in real: print(f"   from {a}: real {real[a]:.2f} | dealt to wrong goods: mean {np.mean(gr[a]):.2f} 95% {np.percentile(gr[a], 95):.2f} as good {np.mean(np.array(gr[a]) >= real[a]):.1%} | late signals: mean {np.nanmean(late[a]):.2f} 95% {np.nanpercentile(late[a], 95):.2f} as good {np.mean(np.array(late[a]) >= real[a]):.1%}")
# best of round 22's ten forms by luck, since 2018
def ten(cr): return [score(cr, r, n) for n in (1, 5, 21, 63)] + [score(cr, r, n, own=True) for n in (1, 5, 21, 63)]
b = []; T = [x[o11] for x in ten(ch[o11])]
for i in range(150): p = rng.permutation(11); b.append(max(sr(run(size(pd.DataFrame(x.to_numpy()[:, p], x.index, o11), r[o11]), r, cost)["2018":]) for x in T))
print("best of eight forms, dealt at random, since 2018: median", round(np.median(b), 2), "95%", round(np.percentile(b, 95), 2), "| 0.72 or more in", f"{np.mean(np.array(b) >= .72):.1%}")
