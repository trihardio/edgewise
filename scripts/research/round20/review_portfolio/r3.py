"""Hindsight in the menu: books chosen each January by my own code, no choice at all, and random menus. Only the lab's file table is taken from mix.py."""
from base import *
import base, sys
sys.path.insert(0, str(LAB)); import mix
T = {n: v for n, v in mix.S.items()}; F = {}
for n, v in T.items(): F[n] = (v[1], RES / f"round18/portfolio/cache/{v[0][4:]}.parquet" if v[0].startswith("R18:") else (RES / "round19" / v[0]).resolve())
base.PLACE.update({n: v[0] for n, v in F.items()}); tw = {n for n, v in T.items() if v[7] == "TWD"}; R = panel(F)
f = mix.twd(); f = f / f.shift(1)
for n in R:
    if n in tw: R[n] = (1 + R[n]) * f.reindex(R.index).fillna(1.) - 1
    R[n] -= T[n][5] / 365
gap = {n: round(float((R[n] - mix.load()[n]).abs().max()), 6) for n in SIX}; print("my panel against the lab's, largest gap", gap)
br = lambda s: f"{s['yr']:.1f}/{s['sharpe']:.2f}/{s['fall']:.1f}"; CAP = dict(cr=.5, id=.4, us=.4)
NOT = {"flow1", "listing1"}; OUT = NOT | {"kick", "prize", "etf", "drain", "paper", "phys", "macro", "tcarry", "volopt"}


def choose(y, k, pool, key):
    h = R.loc[:f"{y-1}-12-31", pool]; T_ = h.notna().sum() / 365; h = h.loc[:, T_ >= .997]; T_ = T_[h.columns]; five = h.rolling(5).sum()
    vol = np.maximum(five.std() * 73 ** .5, .08); ex = (h.mean() * 365 - .04) * T_ / (T_ + 2); sc = (ex / vol if key == "sharpe" else ex).sort_values(ascending=False); c = five.corr(min_periods=200).fillna(0); got = []
    for b in sc.index:
        if sc[b] > 0 and sum(base.PLACE[g] == base.PLACE[b] for g in got) < k and all(c.loc[b, g] < .7 for g in got): got.append(b)
    return got


def run(menus, cap, size): return chain(R, None, cap, size, W={y: weights(R, f"{y}-01-01", menus[y], cap, size) for y in range(2022, 2027)})


pools = dict(lab_pool=[n for n in R if n not in OUT], every_book=[n for n in R if n not in NOT])
for pn, pool in pools.items():
    for key in ("sharpe", "return"):
        for k in (2, 3):
            M = {y: choose(y, k, pool, key) for y in range(2022, 2027)}; print(pn, key, k, "|", {a: br(stats(run(M, ACC[a][1], ACC[a][2]))) for a in ACC}, "| 2022", M[2022] if k == 2 else "")
    M = {y: [n for n in pool if R.loc[:f"{y-1}-12-31", n].notna().sum() >= 364] for y in range(2022, 2027)}; print(pn, "no choice, all books with a year of history |", {a: br(stats(run(M, ACC[a][1], ACC[a][2]))) for a in ACC})
rng = np.random.default_rng(11); pool = pools["lab_pool"]
for a in ACC:
    n_us = 2 if a != "moonshot" else 1; g = []
    for _ in range(200):
        menu = [b for p, n in (("cr", 2), ("id", 2), ("us", n_us)) for b in rng.choice([q for q in pool if base.PLACE[q] == p], n, replace=False)]
        try: s = stats(chain(R, menu, ACC[a][1], ACC[a][2])); g.append((s["yr"], s["sharpe"], s["fall"]))
        except Exception as e: continue
    g = np.array(g); s = stats(chain(R, *ACC[a])); print(a, f"{len(g)} random menus: median {np.median(g, 0).round(2)}, 10th-90th a year {np.percentile(g[:, 0], [10, 90]).round(1)}, lab menu beats {100*(g[:,0]<s['yr']).mean():.0f}% on return, {100*(g[:,1]<s['sharpe']).mean():.0f}% on Sharpe")
