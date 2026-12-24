"""Stops and targets drawn from measured ranges (src/lemma/brief/horizons.py) against the present ones, on the best and worst 5% of the ranking, both sides, and on random coins of the same days.
The range: the coin's usual 7-day move, sigma = sqrt(7 x (0.7 fast + 0.3 long-run variance)) as the app does. How far price usually travels inside the week, in sigmas, is measured on earlier years only."""
import json
import sys

from g1_grades import CUT
from rank import *
from walk import walk

cfg = json.loads((RS.parents[1] / "config/horizons/coin.json").read_text(encoding="utf-8"))["families"]["coin"]["spans"]["1w"]
print("the app's 1-week range:", {k: cfg[k] for k in ("h", "mix", "z")})
x = np.log(close.clip(lower=1e-12))
r2 = x.diff() ** 2
fast, allv = r2.ewm(alpha=.06, min_periods=20).mean(), r2.expanding(20).mean()
a, b, rest = cfg["mix"]
med, slow = r2.ewm(halflife=63, min_periods=20).mean(), r2.ewm(halflife=756, min_periods=20).mean()
SG = np.sqrt(7 * (a * fast + b * med + (1 - a - b) * (allv if rest == "all" else slow))).to_numpy()
h, l, c = (pd.DataFrame(daily(k)) for k in ("high", "low", "close"))
pc = c.shift(1)
tr = np.maximum(h - l, np.maximum((h - pc).abs(), (l - pc).abs()))
ATR = (tr.ewm(alpha=1 / 14, min_periods=14).mean() / c).to_numpy()
F = np.load(H / "data/fwd.npz")
U = TOP[200]
yr = days.year.to_numpy()
up, dn, end = np.log1p(F["mfe7"]) / SG, np.log1p(np.maximum(F["mae7"], -.99)) / SG, np.log1p(np.maximum(F["ret7"], -.99)) / SG
QT = {}
for y in range(2022, 2027):
    m = (np.arange(len(days)) < days.get_loc(pd.Timestamp(f"{y}-01-01")) - 9)[:, None] & U
    QT[y] = {"up": lambda q, v=up[m][np.isfinite(up[m])]: np.quantile(v, q), "dn": lambda q, v=dn[m][np.isfinite(dn[m])]: np.quantile(v, q), "end": lambda q, v=end[m][np.isfinite(end[m])]: np.quantile(v, q)}
    print(y, "touch above, 50/75/90/95% of weeks stay under:", [round(float(QT[y]["up"](q)), 2) for q in (.5, .75, .9, .95)], "below:", [round(float(QT[y]["dn"](q)), 2) for q in (.5, .25, .1, .05)], "end 10/90%:", [round(float(QT[y]["end"](q)), 2) for q in (.1, .9)])
sc = combined(COMBOS["flow+floww"], U)
P = {}
for s, m in ((1, (sc >= .95) & ~BAN), (-1, sc <= .05)):
    d, i = np.nonzero(m & (yr >= 2022)[:, None] & np.isfinite(SG) & np.isfinite(ATR) & np.isfinite(F["entry"]))
    P[s] = (d, i)
rng = np.random.default_rng(8)
pool = {d: np.flatnonzero(U[d] & np.isfinite(SG[d]) & np.isfinite(ATR[d]) & np.isfinite(F["entry"][d])) for d in np.unique(np.r_[P[1][0], P[-1][0]])}


def lv(d, i, side, kind, q):
    """Distance from the entry (share of price) of the level that q of earlier weeks did not touch; adverse or favourable."""
    adverse = (kind == "stop")
    y = yr[d]
    z = np.empty(len(d))
    for v in np.unique(y):
        if (side > 0) == adverse:
            z[y == v] = QT[v]["dn"](1 - q)
        else:
            z[y == v] = QT[v]["up"](q)
    return np.abs(np.expm1(z * SG[d, i]))


inf = lambda d, i, s: np.inf
at = lambda k: (lambda d, i, s: k * ATR[d, i])
st_, tg = lambda q: (lambda d, i, s: lv(d, i, s, "stop", q)), lambda q: (lambda d, i, s: lv(d, i, s, "target", q))
G = {"none, 7 days": (inf, inf, 7), "none, 14 days": (inf, inf, 14),
     "NOW swing: 3 ATR, 2R, 30 days": (at(3), at(6), 30), "NOW squeeze: 2.5 ATR, 2R, 30 days": (at(2.5), at(5), 30), "NOW limit style: 1 ATR, 3R, 10 days": (at(1), at(3), 10), "1.5 ATR, 2R, 7 days": (at(1.5), at(3), 7),
     "range: stop 90, target 90": (st_(.9), tg(.9), 7), "range: stop 90, no target": (st_(.9), inf, 7), "range: stop 95, no target": (st_(.95), inf, 7), "range: stop 75, no target": (st_(.75), inf, 7),
     "range: stop 75, target 90": (st_(.75), tg(.9), 7), "range: stop 95, no target, 14 days": (st_(.95), inf, 14), "range: no stop, target 90": (inf, tg(.9), 7), "range: no stop, target 95": (inf, tg(.95), 7),
     "TRAP: stop 95, target 50": (st_(.95), tg(.5), 7), "TRAP: no stop, target 50": (inf, tg(.5), 7), "wide: stop 50% away, 7 days": (lambda d, i, s: .5, inf, 7), "wide: stop 30% away, 7 days": (lambda d, i, s: .3, inf, 7)}


def slices(d, net):
    return pd.Series(net).groupby(d).mean().reindex(range(int(d.min()), int(d.max()) + 1))


rows = []
for nm, (S, T, hold) in G.items():
    z = {}
    for s in (1, -1):
        d, i = P[s]
        a, b = S(d, i, s), T(d, i, s)
        r = walk(d, i, np.full(len(d), s), np.minimum(a, .95) if np.ndim(a) else a, np.minimum(b, .95) if s < 0 and np.ndim(b) else b, hold)
        j = np.array([rng.choice(pool[k]) for k in d])
        a2, b2 = S(d, j, s), T(d, j, s)
        w = walk(d, j, np.full(len(d), s), np.minimum(a2, .95) if np.ndim(a2) else a2, np.minimum(b2, .95) if s < 0 and np.ndim(b2) else b2, hold)
        ok = r.net.notna()
        v = r.net[ok]
        z[s], z[(s, "c")] = slices(d, r.net), slices(d, w.net)
        rows.append(dict(plan=nm, side="long" if s > 0 else "short", won=100 * (v > 0).mean(), avg=100 * v.mean(), win=100 * v[v > 0].mean(), loss=100 * v[v <= 0].mean(), worst=100 * v.min(), stopped=100 * (r.why[ok] == 1).mean(), target=100 * (r.why[ok] == 2).mean(),
                         R=(v / np.broadcast_to(a, d.shape)[ok]).mean() if np.ndim(a) else np.nan, hrs=r.hours[ok].mean(), ctl_won=100 * (w.net.dropna() > 0).mean(), ctl=100 * w.net.mean()))
    pair, cp = (z[1] + z[-1]) / 2, (z[(1, "c")] + z[(-1, "c")]) / 2
    m, t, n = nw(pair.to_numpy(), hold)
    mc, tc, _ = nw((pair - cp).to_numpy(), hold)
    y_ = pair.groupby(yr[pair.index]).mean() * 100
    rows.append(dict(plan=nm, side="PAIR", won=100 * (pair.dropna() > 0).mean(), avg=100 * m, worst=100 * pair.min(), R=m / pair.std() * (365 / hold) ** .5, hrs=np.nan, ctl_won=100 * (cp.dropna() > 0).mean(), ctl=100 * np.nanmean(cp), t=t, t_vs=tc, yrs=" ".join(f"{v:+.1f}" for v in y_)))
T = pd.DataFrame(rows).round(2)
T.to_csv(H / "data/r1.csv", index=False)
pd.set_option("display.width", 250)
print("picks", len(P[1][0]), "long", len(P[-1][0]), "short")
print(T[T.side != "PAIR"].drop(columns=["t", "t_vs", "yrs"]).to_string(index=False))
print("both sides together, half the money each; R column = yearly Sharpe of one slice a period")
print(T[T.side == "PAIR"][["plan", "won", "avg", "worst", "R", "t", "ctl_won", "ctl", "t_vs", "yrs"]].to_string(index=False))
