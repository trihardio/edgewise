"""What books reviewed in round 22 add (hindsight: they were found today), benchmarks at the same swings, days of the week, and the gain of the bitcoin short tested in pairs. 2x costs."""
from acc import *
import lib
R22 = H.parents[0]; NEW = dict(nq=("review_nq_day/returns_nasdaq_day_book_1min_late.csv", "us", 24.1, 20.2, 0), venue22=("review_paper_gap/returns_venue_fade_all128_own.csv", "cr", 16.9, 15.0, 2.), lean22=("review_coin_books_2/returns_lean_two_accounts_in_one_all_coins.csv", "cr", 57.5, 54.1, 1.), crowdfade=("review_coin_books_2/returns_crowd_fade_rebuilt.csv", "cr", 41.4, 33.5, 1.), coinpick=("review_picks_coins/returns_coin_pick_book_rebuilt.csv", "cr", 39.5, 21.3, 1.))
S = {}
for n, (f, p, a, b, g) in NEW.items():
    d = pd.read_csv(R22 / f); s = pd.Series(d.iloc[:, 1].to_numpy(float), pd.DatetimeIndex(pd.to_datetime(d.iloc[:, 0], utc=True, format="mixed")).tz_localize(None).normalize().as_unit("ns")); s = s[~s.index.duplicated()]; s = s.reindex(pd.date_range(s.index[0], s.index[-1])).fillna(0)
    live = s != 0; S[n] = s - live * (np.log1p(a / 100) - np.log1p(b / 100)) / 365 / live.mean(); PL[n] = p; G[n] = g
Z = pd.concat([R2, pd.DataFrame(S).reindex(R2.index)], axis=1); ALLH, T = ("erc", "minvar", "half", "money"), (12, 24, 45); HP = [n for n in REAL if n in HEDGED]
def avg(pools, g=2.):
    W = {}
    for y in range(2022, 2027):
        q = []
        for p in pools:
            for t in T:
                ns, ex, _ = menu(Z, y, p, t)
                for h in ALLH: q.append(weights(Z, y, ns, ex, h, g).to_dict())
        W[y] = pd.DataFrame(q).fillna(0).mean()
    return chain(Z, W, g), W
rows = {}; old = {"venue", "lean", "leanv", "leanokx"}; keep = {}
for nm, hp in (("hedged", HP), ("+ Nasdaq day book", HP + ["nq"]), ("+ repaired Venue Fade", [n for n in HP if n != "venue"] + ["venue22"]), ("+ wider Lean", [n for n in HP if n not in old - {"venue"}] + ["lean22"]), ("+ Crowd Fade", HP + ["crowdfade"]), ("+ Coin Pick Book", HP + ["coinpick"]), ("+ all five", [n for n in HP if n not in old] + list(NEW))):
    x, W = avg((hp,)); keep[nm] = x; rows[nm] = green(x, True) | {"2026 new": round(sum(W[2026].get(n, 0) * money([n], 2.).iloc[0] for n in NEW), 2)}
base = keep["hedged"]
def tdiff(a, b): d = (a / a.std() - b / b.std())[:"2026-11-30"].resample("ME").sum(); return d.mean() / d.std() * len(d) ** .5
for nm in keep: rows[nm]["t"] = tdiff(keep[nm], base) if nm != "hedged" else 0
F = pd.read_parquet(H / "data/F.parquet"); v = base[:"2026-11-30"].std()
for h, nm in (("spy", "S&P 500, same swings"), ("btc", "bitcoin, same swings")): f = F[h].loc[base.index[0]:"2026-11-30"]; rows[nm] = green(f * v / f.std(), True)
m = pd.concat([F.spy * .5, F.btc * .15], axis=1).sum(axis=1).loc[base.index[0]:"2026-11-30"]; rows["50% S&P + 15% bitcoin, same swings"] = green(m * v / m.std(), True); rows["Treasury bills"] = green(tb.loc[base.index[0]:"2026-11-30"] + 1e-12 * np.arange(len(tb.loc[base.index[0]:"2026-11-30"])), True)
t = pd.DataFrame(rows).T; t.to_csv(H / "data/e9.csv"); print(t[["yr", "sr", "dd", "day", "wkday", "week", "month", "wd", "wm", "rm", "years", "2026 new", "t"]].map(lambda q: q if isinstance(q, str) else round(q, 1)).to_string())
