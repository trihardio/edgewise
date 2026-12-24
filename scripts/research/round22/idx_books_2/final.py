"""Hand-in: returns files and the numbers of report.md. Careful table (repaired prices, refitted nets) first, the others beside it."""
from eng import *
s = D("new"); ex = s.ser(s.rate)["2011":]; over = lambda r: (r - ex.reindex(r.index).fillna(0)).mean() / r.std() * 243 ** .5; rd = lambda f: pd.read_csv(ME / f"data/{f}.csv", index_col="date", parse_dates=True)
def show(n, r):
    z = st(r); m = lambda f: 100 * ((1 + r).groupby(r.index.to_period(f)).prod() > 1).mean(); y = r.groupby(r.index.year); best = (1 + r).groupby(r.index.year).prod().idxmax()
    e = (1 + r).to_numpy(); rng = np.random.default_rng(2); k = 60; i = (rng.integers(0, len(e) - k, (3000, 243 * 3 // k + 1))[:, :, None] + np.arange(k)).reshape(3000, -1); p = np.cumprod(e[i], 1); half = float((p / np.maximum.accumulate(p, 1)).min(1).__lt__(.5).mean())
    print(f"{n:44s} {z['cagr']:.1f}% Sh {z['sh']:.2f} (over bills {over(r):.2f}) fall {z['dd']:.1f} | days {100 * (r[r != 0] > 0).mean():.0f} weeks {m('W'):.0f} months {m('M'):.0f} worst day {100 * r.min():.1f}% average up {100 * r[r > 0].mean():.2f} down {100 * r[r < 0].mean():.2f} | without {best}: {st(r[r.index.year != best])['cagr']:.1f}% | halved within 3 years {half:.1%} | {yrs(r)}")
print(f"days {len(ex)}, {ex.index[0].date()} to {ex.index[-1].date()}")
for w in ("new", "mix", "lab", "old"):
    for cx in (1, 2):
        q = rd(f"sooner_{w}_cx{cx}"); show(f"{w} cost {cx} as it runs", q.live); show(f"{w} cost {cx} SOONER, band chosen", q.chosen); show(f"{w} cost {cx} sooner, nine bands", q["mean"]); show(f"{w} cost {cx} sooner, band 3%", q.sooner3)
rd("sooner_new_cx1").chosen.rename("ret").to_csv(ME / "returns_vote_book_sooner.csv")
for w in ("new", "mix", "old"):
    for nm in ("Three", "Ten"): show(f"{w} Neural {nm}, five days", rd(f"stagger_{nm}_{w}_cx1").ret)
rd("stagger_Three_new_cx1").ret.to_csv(ME / "returns_neural_three_five_days.csv")
t = pd.read_csv(ME / "trials.csv"); print("versions tried", int(t.versions.sum()))
