"""Petrol: take the quote as the start and ask what the forecast adds (walk-forward logit), and whether YES is dear."""
from gaslib import *
import logit
m = markets(); a = series(m)["2026-03-25":]; C = pd.read_pickle(D / "data/gas/fc.pkl"); fee = lambda P: .07 * P * (1 - P)
q = pd.read_csv(D / "data/pk/KXAAAGASD.tsv", sep="\t", names=QC).merge(m[["t", "d", "f", "r"]], on="t"); q["yes"] = (q.r == "yes") * 1.; q["h"] = pd.to_datetime(q.ts, unit="s").dt.hour; q["mid"] = (q.bid + q.ask) / 2; q["dy"] = a.diff().reindex(q.d).to_numpy(); q["d1"] = a.diff().shift(1).reindex(q.d).to_numpy()
lg = lambda x: np.log(x.clip(.01, .99) / (1 - x.clip(.01, .99)))
def pr(n, pl, c, d):
    g = pl.groupby(d).sum(); mo = pl.groupby(d.dt.month).sum().round(1).to_dict(); print(f"{n:34s} bets {len(pl):4d} days {len(g):3d} {100 * pl.mean():+.1f}c a bet, {100 * pl.sum() / c.sum():+.1f}% of cost, day t {g.mean() / g.std() * len(g) ** .5:+.1f} | by month", mo)
print("up days", (a.diff() > 0).mean().round(2), "monthly change c", (a.resample("ME").last().diff() * 100).round(0).to_dict().values())
for h in (14, 16, 18, 20, 22, 0, 2):
    z = q[(q.h == h) & q.mid.between(.12, .65) & (q.bid > 0)]; pr(f"NO, quote 12-65c, hour {h}", z.bid - z.yes - fee(z.bid), 1 - z.bid + fee(z.bid), z.d)
    for nm, k in (("after a rise", z.d1 > 0), ("after a fall", z.d1 < 0)): w = z[k]; pr("   " + nm, w.bid - w.yes - fee(w.bid), 1 - w.bid + fee(w.bid), w.d)
    z = q[(q.h == h) & q.mid.between(.35, .88) & (q.ask < 1)]; pr(f"YES, quote 35-88c, hour {h}", z.yes - z.ask - fee(z.ask), z.ask + fee(z.ask), z.d)
for h, late in ((16, 0), (18, 0), (22, 1), (0, 1), (2, 1)):
    o = C[late, "all", 10]; z = q[(q.h == h) & q.d.isin(o.index) & (q.ask < 1) & (q.bid > 0) & (q.ask - q.bid < .3)].copy(); mu = a.shift(1).reindex(z.d).to_numpy() * 100 + o.e.reindex(z.d).to_numpy(); s = o.s.reindex(z.d).to_numpy()
    z["P"] = stats.t.sf((z.f * 100 - mu) / s / .85, 5); z["pm"] = lg(z.mid); z["pp"] = lg(z.P); z["z1"] = z.d1 * 100 * z.mid * (1 - z.mid) * 4; days = np.sort(z.d.unique())
    for nm, cols in (("quote", ["pm"]), ("quote+model", ["pm", "pp"]), ("quote+model+last move", ["pm", "pp", "z1"])):
        P = pd.Series(np.nan, z.index)
        for i in range(60, len(days), 5):
            tr = z[z.d < days[i]]; te = z[z.d.isin(days[i:i + 5])]; g = logit.fit(tr[cols], tr.yes); P[te.index] = logit.prob(g, te[cols])
        w = z[P.notna()]; p = P.dropna(); L = lambda x: -(w.yes * np.log(x.clip(.003, .997)) + (1 - w.yes) * np.log(1 - x.clip(.003, .997))).mean(); print(f"hour {h} {nm}: loss {L(p):.4f} against quote {L(w.mid):.4f}, model alone {L(w.P):.4f}; weights {g.round(2)}")
        for ed in (.02, .05):
            y = w[p - w.ask - fee(w.ask) > ed]; n = w[w.bid - p - fee(w.bid) > ed]; pr(f"   edge {ed}", pd.concat([y.yes - y.ask - fee(y.ask), n.bid - n.yes - fee(n.bid)]), pd.concat([y.ask + fee(y.ask), 1 - n.bid + fee(n.bid)]), pd.concat([y.d, n.d]))
