"""Weekly Report Rank with the start day taken out: five panels, each decided on another session of the five, each with its own rolling choice of score and
shape (all 96 of family 5: that is the claim), one fifth of the money in each. Also the same with the choice held to the report+price score, which an earlier
incomplete data set had picked every year. Controls at the same five start days: reports of the wrong company, price facts only."""
import numpy as np, pandas as pd
import book as B, state
from chain import chain
from final2 import one, ALL, REP, YR
L = B.L; PLAIN = ["p_ni4", "roe", "p_bk", "g_core", "cfo_a"]


def scores(p):
    yy = YR[p.t.to_numpy().astype(int)]
    return {"report": state.score(p, REP), "report+price": state.score(p, ALL), "price": state.score(p, state.PX), "plain": p[PLAIN].mean(axis=1).where(yy >= 2021).to_numpy()}


def stitch(p, S, pick):
    """each year's score is the one chosen for that year"""
    yy = YR[p.t.to_numpy().astype(int)]; s = np.full(len(p), np.nan)
    for y, c in pick.items(): s[yy == y] = S[c.split("|")[0]][yy == y]
    return s


if __name__ == "__main__":
    out = {}; wrong = {}; add = lambda n, r: out.setdefault(n, []).append(r)
    for off in range(5):
        p = state.panel(off); S = scores(p); F = state.family(p, S); pick = {y: v[0] for y, v in chain(F, k=1)[1].items()}; nar = {y: v[0] for y, v in chain(F[[c for c in F if c.startswith("report+price|")]], k=1)[1].items()}
        s = stitch(p, S, pick); r = one(p, s, pick, cap=2e7); add("CLAIM, a fifth on each start day", r); print(B.line(f"start day {off}", r), list(pick.values()), flush=True)
        add("  2x costs", one(p, s, pick, cap=2e7, k=2.)); add("  one session later", one(p, s, pick, cap=2e7, lag=1)); add("  Rp 1 bn in all", one(p, s, pick, cap=2e8)); add("  price facts only, same shapes", one(p, S["price"], pick, cap=2e7))
        add("  report+price score only", one(p, S["report+price"], nar, cap=2e7)); add("  price score only, own choice", one(p, S["price"], {y: v[0] for y, v in chain(F[[c for c in F if c.startswith("price|")]], k=1)[1].items()}, cap=2e7)); add("  all 96 rules, no choice", F["2023":].mean(axis=1))
        for q in range(8):
            g = np.random.default_rng(100 * off + q); z = p.copy(); u = g.random(len(z)); o1 = np.lexsort((np.arange(len(z)), z.t)); o2 = np.lexsort((u, z.t)); X = z[REP].to_numpy().copy(); X[o1] = X[o2]; z[REP] = X; wrong.setdefault(q, []).append(one(z, stitch(z, scores(z), pick), pick, cap=2e7))
    m = lambda x: pd.concat(x, axis=1).mean(axis=1)
    for n, x in out.items(): print(B.line(n, m(x)))
    r = m(out["CLAIM, a fifth on each start day"]); d = pd.DataFrame([L.st(m(x)) for x in wrong.values()]); print("wrong company, 8 draws of the five-day mix: a year mean", round(d.cagr.mean(), 1), "best", d.cagr.max(), "Sharpe mean", round(d.sh.mean(), 2), "best", d.sh.max(), "fall mean", round(d.dd.mean(), 1))
    ew = pd.Series(np.load(B.D / "ew.npy"), B.IDX).pct_change()["2023":]; b = r.cov(ew) / ew.var(); a = r - b * ew; print("beta to the average liquid stock", round(b, 2), "alpha a year", round(100 * a.mean() * 243, 1), "t", round(a.mean() / a.std() * len(a) ** .5, 2))
    y = r.index.year; print("without its best year:", {int(k): round(100 * ((1 + r[y != k]).prod() ** (243 / (y != k).sum()) - 1), 1) for k in (2025,)})
    v = pd.read_csv(B.ME / "returns_report_vote_book.csv", index_col=0, parse_dates=True).ret; x = pd.concat([r, v], axis=1).dropna(); print("correlation with the Report Vote Book", round(x.corr().iloc[0, 1], 2)); print(B.line("half and half", x.mean(axis=1)))
    pd.DataFrame({"date": r.index.date, "ret": r.to_numpy()}).to_csv(B.ME / "returns_weekly_report_rank.csv", index=False)
