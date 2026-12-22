"""Honesty checks on the common rule: truncated recompute, one-day-late signal, random entries matched on coin, side and month, 01:00 prices."""
import sys
from rules import *

RULE = dict(N=7, hi=("pay", 4), lo=-4, gate=0, cn=1)


def run(P, va, vb, A, B, slots=10, lev=1, rule=RULE):
    tr = trades(P, va, vb, **rule)
    x = tr[(tr.t >= A) & (tr.t < B)].reset_index(drop=True)
    rng = np.random.default_rng(7)
    bad = 0
    for q in x.sample(min(20, len(x)), random_state=1).itertuples():                 # only what was known at the open of the entry day
        c = [q.coin]
        T = {k: v.loc[: q.t, c].copy() if k != "elig" else v.loc[: q.t, c] for k, v in P.items()}
        for k in T:
            if k not in ("o_a", "o_b", "elig"):
                T[k].iloc[-1] = np.nan
        s, g = signal(T, rule["N"])
        w = g.diff().rolling(30, min_periods=14).std()
        ok = abs(abs(s.iloc[-1, 0]) * 1e4 - q.s) < 1e-3 and np.sign(s.iloc[-1, 0]) == q.side and abs(s.iloc[-1, 0]) > rule["cn"] * w.iloc[-1, 0]
        bad += not ok
    print("truncated recompute: wrong", bad, "of", min(20, len(x)))
    show = lambda t, r: print(t, {k: (round(float(v), 1) if not isinstance(v, str) else v) for k, v in r.items() if k in ("n", "green", "weeks", "worst_d", "win", "need", "net", "yr", "dd", "sharpe", "by_year")})  # noqa: E731
    show("rule", stats(tr, A, B, slots, lev))
    show("2x cost", stats(trades(P, va, vb, **rule, k=2.0), A, B, slots, lev))
    show("signal a day late", stats(trades(P, va, vb, **rule, lag=1), A, B, slots, lev))
    if P["o1_a"].notna().any().any() and P["o1_b"].notna().any().any():
        Q = dict(P, o_a=P["o1_a"], o_b=P["o1_b"])                                    # trades and marks an hour later; the gate then uses 01:00 too
        show("trades at 01:00", stats(trades(Q, va, vb, **rule), A, B, slots, lev))
    oa, ob, fa, fb = (P[k] for k in ("o_a", "o_b", "fund_a", "fund_b"))
    c = side_cost(oa.columns, va, vb)
    means = []
    for _ in range(200):
        v = []
        for q in x.itertuples():
            days = oa.index[(oa.index.year == q.t.year) & (oa.index.month == q.t.month)]
            days = days[oa[q.coin].reindex(days).notna().to_numpy() & ob[q.coin].reindex(days).notna().to_numpy()]
            e = rng.choice(days)
            r = pd.date_range(e, periods=q.days, freq="D")
            u = min(r[-1] + pd.Timedelta(days=1), oa.index[-1])
            pa, pb = oa[q.coin].get(u, np.nan) / oa[q.coin][e], ob[q.coin].get(u, np.nan) / ob[q.coin][e]
            f = (fa[q.coin].reindex(r) - fb[q.coin].reindex(r)).sum()
            v.append(rng.choice([-1, 1]) * (np.nan_to_num(pb - pa) + f) - 2 * c[q.coin] if False else q.side * (np.nan_to_num(pb - pa) + f) - 2 * c[q.coin])
        means.append(np.mean(v))
    print(f"random day in the same month, same coin, side and hold: net {np.mean(means) * 100:.2f}% a trade, 95th pct {np.percentile(means, 95) * 100:.2f}% against the rule's {x.net.mean() * 100:.2f}%")
    y = x.net.sort_values()
    p, n, _ = book(tr, A, B, slots, lev)
    print("without the best 10 days:", round(p.sort_values().iloc[:-10].sum() / ((B - A).days / 365.25), 2), "% a year; days with a position", int((n > 0).sum()), "of", len(n), "; red days mean", round(p[(n > 0) & (p <= 0)].mean(), 3), "green mean", round(p[p > 0].mean(), 3))
    print("stress", stress(tr, P, A, B, slots, lev), "| longest run of red days", int((p[n > 0] <= 0).astype(int).groupby((p[n > 0] > 0).cumsum()).sum().max()))


if __name__ == "__main__":
    P = pd.read_pickle(D / "panel_bb_design.pkl")
    P["elig"] = eligible(P, 40)
    run(P, "binance", "bybit", U("2021-01-01"), U("2024-01-01"))
