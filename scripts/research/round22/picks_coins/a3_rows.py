"""The swing rows as they were shown: every day 2022 to 2026, every perpetual, buy at 04:00 UTC with the row's own stop and its 2R target, at most 30 days.
First day of each spell only (a row that stays listed is one pick). Control: another coin of the same day with the same stop and target."""
from p1_patterns import PT
from rank import *
from walk import walk

rng = np.random.default_rng(3)
alive = close.notna().to_numpy()
liq = pd.DataFrame(np.nan_to_num(daily("qv"))).rolling(20, min_periods=5).median().to_numpy()
use = (days >= "2022")[:, None]
ramp = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1)
ev = []
for k in ("donchian", "squeeze", "crash"):
    sh, stop, fired = np.nan_to_num(PT[f"{k}_share"]), PT[f"{k}_stop"], PT[f"{k}_fired"] > 0
    row = (sh >= .6) & np.isfinite(stop) & (stop > 0) & (stop < 1) & alive & use
    new = row & ~(pd.DataFrame(row.astype(float)).shift(1).rolling(5, min_periods=1).max().fillna(0).to_numpy() > 0)
    for tag, m in (("listed", new), ("fired", fired & row & ~(pd.DataFrame((fired & row).astype(float)).shift(1).rolling(5, min_periods=1).max().fillna(0).to_numpy() > 0))):
        d, i = np.nonzero(m)
        ev.append(pd.DataFrame(dict(strat=k, tag=tag, d=d, i=i, stop=stop[d, i], share=sh[d, i], checks=PT["L_checks"][d, i], fired=fired[d, i])))
E = pd.concat(ev, ignore_index=True)
E["score"] = 20 + 30 * ramp(E.share, .5, 1) + 20 * E.checks / 6 + 10  # tradegrade.py: a C strategy, reward to risk 2
E["liq"] = liq[E.d, E.i]
r = walk(E.d, E.i, np.ones(len(E)), E.stop.clip(upper=.95), 2 * E.stop, 30)
E = pd.concat([E, r], axis=1)
# control: a random coin of the same day, same stop and target
pool = {d: np.flatnonzero(alive[d] & (liq[d] >= 2e6)) for d in E.d.unique()}
E["j"] = [rng.choice(pool[d]) if len(pool[d]) else -1 for d in E.d]
q = E.j >= 0
c = walk(E.d[q], E.j[q], np.ones(q.sum()), E.stop[q].clip(upper=.95), 2 * E.stop[q], 30)
E.loc[q, "cnet"] = c.net.to_numpy()
E["R"], E["cR"] = E.net / E.stop, E.cnet / E.stop
E.to_parquet(H / "data/rows.parquet")
E["yr"] = days.year.to_numpy()[E.d]


def line(n, x):
    x = x.dropna(subset=["R"])
    day = x.groupby("d").R.mean()
    diff = (x.R - x.cR).groupby(x.d).mean()
    s = pd.Series(np.nan, range(len(days)))
    m, t, nd = nw(day.reindex(range(int(day.index.min()), int(day.index.max()) + 1)).to_numpy(), 20)
    m2, t2, _ = nw(diff.dropna().to_numpy(), 20)
    print(f"{n:26s} n {len(x):6d} days {nd:5d} | target hit {100 * (x.why == 2).mean():.0f}% stop {100 * (x.why == 1).mean():.0f}% | won {100 * (x.R > 0).mean():.0f}% | avg {x.R.mean():+.3f}R day-avg {m:+.3f} (t {t:+.1f}) net {100 * x.net.mean():+.2f}% stop {100 * x.stop.mean():.0f}% | control {x.cR.mean():+.3f}R, row minus control {m2:+.3f} (t {t2:+.1f}) |",
          " ".join(f"{y}:{v:+.2f}" for y, v in x.groupby("yr").R.mean().items()))


for k in ("donchian", "squeeze", "crash"):
    for tag in ("listed", "fired"):
        line(f"{k} {tag}", E[(E.strat == k) & (E.tag == tag)])
L = E[E.tag == "listed"]
line("all listed", L)
line("all listed, over $5M a day", L[L.liq >= 5e6])
print("by the screener's own score")
for a, b in ((0, 45), (45, 55), (55, 65), (65, 101)):
    line(f"score {a}-{b}", L[(L.score >= a) & (L.score < b)])
for n in range(1, 7):
    line(f"chart checks {n}", L[L.checks == n])
sc = combined(COMBOS["flow+floww"], TOP[200])
L = L.assign(p=sc[L.d, L.i])
for a, b in ((0, .2), (.2, .8), (.8, 1.01)):
    line(f"our rank {a}-{b}", L[(L.p >= a) & (L.p < b)])
