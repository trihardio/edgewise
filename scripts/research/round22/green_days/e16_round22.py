"""What the books of round 22 add (hindsight: they were found today), a luck check with accounts of random books, books by day of the week, and the Sharpe a green share needs. Yearly renewal, no carry, 2x costs."""
from acc import *

from scipy.stats import norm, spearmanr
R22 = H.parents[0]; fx = pd.read_parquet(H / "data/idr.parquet").iloc[:, 0]; A = ("erc", "minvar", "half", "money"); TT = (12, 24, 45)
# file, place, yearly return at 1x and at 2x costs as its lab or reviewer gives them, crypto gross, book it replaces
NEW = dict(freshfd=("us_books_2/returns_filing_drift_fresh_hedged.csv", "us", 31.7, 23.1, 0, "fasth"), votesoon=("idx_books_2/returns_vote_book_sooner.csv", "id", 35.7, 29.8, 0, "vote"), overlooked=("nasdaq_small/returns_overlooked_results_simple_hedged.csv", "us", 14.1, 8.1, 0, None), nq=("review_nq_day/returns_nasdaq_day_book_1min_late.csv", "us", 24.1, 20.2, 0, None),
    venue22=("review_paper_gap/returns_venue_fade_all128_own.csv", "cr", 16.9, 15.0, 2., "venue"), lean22=("review_coin_books_2/returns_lean_two_accounts_in_one_all_coins.csv", "cr", 57.5, 54.1, 1., "lean leanv leanokx"), crowdfade=("review_coin_books_2/returns_crowd_fade_rebuilt.csv", "cr", 41.4, 33.5, 1., None), coinpick=("review_picks_coins/returns_coin_pick_book_rebuilt.csv", "cr", 39.5, 21.3, 1., None))
S = {}
for n, (f, p, a, b, g, _) in NEW.items():
    d = pd.read_csv(R22 / f); s = pd.Series(d.iloc[:, 1].to_numpy(float), pd.DatetimeIndex(pd.to_datetime(d.iloc[:, 0], utc=True, format="mixed")).tz_localize(None).normalize().as_unit("ns")); s = s[~s.index.duplicated()]; s = s.reindex(pd.date_range(s.index[0], s.index[-1])).fillna(0)
    live = s != 0; s = s - live * (np.log1p(a / 100) - np.log1p(b / 100)) / 365 / live.mean(); S[n] = (1 + s) * (1 + fx.reindex(s.index).fillna(0)) - 1 if p == "id" else s; PL[n] = p; G[n] = g
Z = pd.concat([R2, pd.DataFrame(S).reindex(R2.index)], axis=1); HP, RE = [n for n in REAL if n in HEDGED - CARRY], [n for n in REAL if n not in CARRY]; NH = {"freshfd", "overlooked", "venue22", "lean22", "crowdfade", "coinpick", "nq"}
def avg(add, g, cap, pools=("hedged", "all"), hows=A):
    out = {n for a in add for n in (NEW[a][5] or "").split()}; W = {}
    for y in range(2022, 2027):
        q = []
        for p in pools:
            pl = [n for n in (HP if p == "hedged" else RE) if n not in out] + [a for a in add if p == "all" or a in NH]
            for t in TT:
                ns, ex, _ = menu(Z, y, pl, t)
                for h in hows: q.append(weights(Z, y, ns, ex, h, g, cap).to_dict())
        W[y] = pd.DataFrame(q).fillna(0).mean()
    return chain(Z, W, g), W
if __name__ == "__main__":
    CALM, RICH = ((2., 1.), dict(cr=.5, id=.4, us=.5)), ((3., 1.5), dict(cr=.35, id=.35, us=.5)); rows, keep = {}, {}
    for nm, (g, cap) in (("calm", CALM), ("rich", RICH)):
        for tag, add in [("as it is", ())] + ([(f"with {a}", (a,)) for a in NEW] if nm == "calm" else []) + [("with the five reviewed", ("nq", "venue22", "lean22", "crowdfade", "coinpick")), ("with all eight", tuple(NEW))]:
            x, W = avg(add, g, cap); keep[nm, tag] = x; s = green(x, True); df = (x - keep[nm, "as it is"])[:"2026-11-30"].resample("ME").sum(); rows[f"{nm}, {tag}"] = {k: s[k] for k in ("yr", "sr", "dd", "day", "week", "month", "wd", "wm", "rw", "rm", "years")} | {"t": df.mean() / max(df.std(), 1e-9) * len(df) ** .5, "m26": 100 * sum(W[2026].get(a, 0) * money([a], g).iloc[0] for a in add)}
    t = pd.DataFrame(rows).T; t.to_csv(H / "data/e16.csv"); print(t.map(lambda v: v if isinstance(v, str) else round(v, 1)).to_string())
    pd.DataFrame({f"{a}, {b}": x for (a, b), x in keep.items()}).to_parquet(H / "data/e16_x.parquet")
    # random accounts: every January 24 books drawn from all that are a year old, the same dollars in each, same limits
    rng = np.random.default_rng(3); g, cap = CALM; o = []
    for _ in range(300):
        W = {}
        for y in range(2022, 2027):
            old = [n for n in ALL if n not in CARRY and R2.loc[:f"{y-1}-12-31", n].notna().sum() >= 364]; ns = list(rng.choice(old, min(24, len(old)), replace=False)); W[y] = weights(R2, y, ns, pd.Series(.1, ns), "money", g, cap)
        s = green(chain(R2, W, g)); o.append([s[k] for k in ("yr", "sr", "dd", "day", "week", "month")])
    print("\n300 accounts of 24 random books (yr, sr, dd, day, week, month), 5th, 50th, 95th percentile"); print(np.percentile(np.array(o), [5, 50, 95], axis=0).round(1))
    # weekday habit of each book: does it last?
    r = R2.loc["2022":"2026-11-30", RE]; r = r.loc[:, r.notna().sum() > 1500]; d = r.index.day_of_week; q = {}
    for tag, m in (("22-24", r.index < "2024-06-15"), ("24-26", r.index >= "2024-06-15")): z = r[m].groupby(d[m]).mean() / r[m].std(); q[tag] = z - z.mean()
    for k in range(7): c = [n for n in r if PL[n] == "cr"] if k > 4 else list(r); print("weekday", k, "habit first half v second half, rank correlation over", len(c), "books", round(spearmanr(q["22-24"].loc[k, c], q["24-26"].loc[k, c])[0], 2), end="; ")
    c = [n for n in r if PL[n] == "cr"]; print("\nall crypto books", round(spearmanr(q["22-24"][c].to_numpy().ravel(), q["24-26"][c].to_numpy().ravel())[0], 2)); print((1e4 * r[c].mean(axis=1).groupby(d).mean()).round(1).to_dict(), "bp, mean crypto book by weekday")
    print("\nSharpe needed for a green share of days, weeks, months:", {p: [round(float(norm.ppf(p / 100) * k ** .5), 1) for k in (365, 365 / 7, 12)] for p in (55, 60, 65, 70, 80, 90, 95, 99)})
