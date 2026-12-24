"""3b. Books picked each January by my own code, and random menus. The lab's panel and its table of places are used only for the pool: every book it counts as running now, the failures too, old forms of a changed book left out."""
from own import *
R = panel(); P = pd.read_parquet(R22 / "portfolio/data/R.parquet"); P = P[P.index >= "2004-01-01"].astype("f4"); t = pd.read_csv(R22 / "portfolio/books.csv", index_col=0)
old = {"flow1", "flow2", "listing1", "lean", "leanc", "leanokx", "leanokx2", "lean_hist", "lean_old", "vote", "vote_old", "voteplus", "nthree", "filing", "fast", "fasth", "fast_x", "fresh_x", "fast_d", "freshplain_d", "venue", "venue_old", "crashnet", "crash_old", "idx9", "leaders", "pyramid", "nrank", "state", "rescue", "myq", "hkq", "sgq"} | {f"three_old{k}" for k in range(5)}      # the last three were never turned into dollars
pool = [n for n in t.index if t.when[n] == "now" and n in P and n not in old]; PLACE.update({n: t.place[n] for n in P if n in t.index})
print("pool of", len(pool), "books:", " ".join(pool)); Q = P.copy(); F5 = Q[pool].rolling(5).sum()
def pick(year, k, by, stop=.7):
    h = Q.loc[:f"{year-1}-12-31", pool]; h = h.loc[:, h.notna().sum() >= 364]; T = h.notna().sum() / 365; ex = h.mean() * 365 - CASH; v = np.maximum(h.std() * 365 ** .5, .08); s = (ex / v if by == "sharpe" else ex) * T / (T + 2); C = F5.loc[:f"{year-1}-12-31", h.columns].corr(min_periods=200); o = []
    for n in s.sort_values(ascending=False).index:
        if s[n] > 0 and sum(PLACE[n] == PLACE[z] for z in o) < k and not any(C.loc[n, z] >= stop for z in o): o.append(n)
    return o
for a, (cap, fc, fu) in ACC.items():
    res = {}
    for k in (2, 3):
        for by in ("sharpe", "return"):
            pcs = []
            for y in range(2022, 2027): pcs.append(chain(Q, pick(y, k, by), cap, fc, fu, years=[y]))
            z = pd.concat(pcs); res[f"{k} a place by {by}"] = tuple(float(stats(z)[q]) for q in ("yr", "dd", "sr")); g = green(z); res[f"{k} a place by {by}"] += (g["day"], g["week"], g["month"])
    print(a, "picked each January (yr, fall, Sharpe, green day/week/month)", res, "| average", round(np.mean([v[0] for v in res.values()]), 1))
print("picked", {y: pick(y, 2, "sharpe") for y in range(2022, 2027)})
rng = np.random.default_rng(11); full = [n for n in pool if Q.loc[:"2021-12-31", n].notna().sum() >= 364]; by = {p: [n for n in pool if PLACE[n] == p] for p in ("cr", "id", "us")}
for a in ("steady", "aggressive", "moonshot"):
    v = []
    for _ in range(150): m = [n for p in by for n in rng.choice(by[p], 2, replace=False)]; v.append(tuple(stats(chain(Q, m, *ACC[a]))[k] for k in ("yr", "dd")))
    v = np.array(v); print(a, "150 random menus of two a place: 5/50/95% of return", np.percentile(v[:, 0], (5, 50, 95)).round(1).tolist(), "fall", np.percentile(v[:, 1], (5, 50, 95)).round(1).tolist(), "| share that beat the account", round(100 * float((v[:, 0] > stats(chain(R, SIX, *ACC[a]))["yr"]).mean()), 1))
