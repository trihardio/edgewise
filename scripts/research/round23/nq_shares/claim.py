"""The final rule and everything the report quotes.
One fund (QQQ). Signals: round 22's band and fade on QQQ and on SPY, night votes of both at 15:45, January weights from earlier years (no opening-range piece). SPY's part is held in QQQ at 0.8.
An order goes out only when the wanted position is 25% of the account or more away from the held one, or is zero. IBKR tiered fees, 1 cent a share a side by day, half a cent in the two auctions, SEC and FINRA fees."""
from small import *
import small
USE = [f"{t}.{k}" for t in ("NQ", "ES") for k in ("band", "fade", "night")]; TH = .25; HG = .8; N = 2000
KW = dict(com=ib, scale=TODAY, fixed=True, theta=TH, half_night=.005)
HERE = shares.HERE
def rule(ps, ws, hedge=HG, lag=0, votes=74): return one(ps, {t: parts(p, lag, votes) for t, p in ps.items()}, ws, hedge)
def setup(minute=False):
    ps = {t: shares.market(t) for t in shares.TAGS}; R, r, ws = weights(ps, USE); ws.loc["NQ.orb"] = 0.
    if minute: ps = {t: shares.market(t, minute_late=True) for t in shares.TAGS}
    return ps, R, r, ws
def line(n, x): s = lib.stats(x); a = lib.stats(x["2023":]); print(f"{n:42s} {s['cagr']:5.1f}% SR {s['sharpe']:.2f} dd {s['dd']:5.1f} | 23-26 {a['cagr']:5.1f}% {a['sharpe']:.2f} | orders {x.attrs.get('orders', 0):.1f} cost {x.attrs.get('cost_bp', 0):.1f}bp | {lib.by_year(x)}", flush=True)
def save(x, n): x = x.copy(); x.index.name = "date"; x.rename("ret").round(8).to_csv(HERE / n)
if __name__ == "__main__":
    ps, R, r, ws = setup(); print(ws.to_string()); q, w1 = rule(ps, ws); D = shares.D
    for u, n in ((("day", "night"), "both"), (("day",), "day"), (("night",), "night")):
        line(f"{n}, no lots or fees ($1m, free, theta 0)", simulate(q, w1, 1e6, scale=TODAY, fixed=True, use=u, half_night=.005))
        for E in (2.5e3, 5e3, 1e4, 13.5e3, 25e3, 5e4, 1e5):
            x = simulate(q, w1, E, use=u, **KW); line(f"{n} ${E:,.0f} IBKR", x)
            if E in (13.5e3, 25e3, 1e5): save(x, f"data/r_{n}_{int(E)}.csv"); save(simulate(q, w1, E, use=u, **KW, mult=2), f"data/r_{n}_{int(E)}_x2.csv")
        k = KW | dict(use=u)
        line(f"{n} $25,000, 2x costs", simulate(q, w1, 25e3, **k, mult=2)); line(f"{n} $25,000, IBKR fixed fee ($1 an order)", simulate(q, w1, 25e3, **(k | dict(com=ibfix)))); line(f"{n} $25,000 at 2x", simulate(q, w1, 25e3, lev=2, **k))
        line(f"{n} history: $25,000 in 2020, real prices", simulate(q, w1, 25e3, com=ib, theta=TH, half_night=.005, use=u))
        for th in (.15, .2, .3, .35): line(f"{n} $25,000, orders from {th:.0%}", simulate(q, w1, 25e3, **(k | dict(theta=th))))
        for h in (0, .6, 1.): line(f"{n} $25,000, SPY part x {h}", simulate(rule(ps, ws, h)[0], w1, 25e3, **k))
        for lg in (1, 2, 3): line(f"{n} $25,000, {5 * lg} min late", simulate(rule(ps, ws, lag=lg)[0], w1, 25e3, **k))
    pm = setup(True)[0]; line("day $25,000, 1 min late", simulate(rule(pm, ws)[0], w1, 25e3, use=("day",), **KW))
    # luck: another day's position path (day half), random nights (night half)
    o = q["NQ"]; m = o["days"] >= "2020-01-01"; f = o["fill"][m]; mv = np.diff(f, axis=1)[:, 1:] / o["O"][m][:, None]; pos = (o["band"] + o["fade"])[m][:, :77]; g = np.random.default_rng(3); sh = lambda a: a.mean() / a.std() * 252 ** .5; y = o["days"][m].year >= 2023
    for lab, k in (("2020-26", np.ones(len(y), bool)), ("2023-26", y)):
        true = sh((pos[k] * mv[k]).sum(1)); tw = np.array([sh((pos[k][g.permutation(k.sum())] * mv[k]).sum(1)) for _ in range(N)]); print(f"luck day {lab}: gross Sharpe {true:.2f}, twins middle {np.median(tw):.2f} best {tw.max():.2f}, as good {(tw >= true).sum()} of {N}")
        nr = np.nan_to_num(o["O"][m] / o["e16"][m] - 1)[k]; v = o["night"][m][k]; true = sh(v * nr); tw = np.array([sh(v[g.permutation(len(v))] * nr) for _ in range(N)]); print(f"luck night {lab}: {true:.2f}, twins middle {np.median(tw):.2f}, as good {(tw >= true).sum()} of {N}; always long {sh(nr):.2f}")
    b = pd.read_parquet(D / "yh/QQQ_1d.parquet"); bh = b["Adj Close"].pct_change(); bh.index = pd.DatetimeIndex(bh.index.date); line("QQQ held, dividends in", bh["2020":"2026-12-24"])
    x = pd.read_csv(HERE / "data/r_both_25000.csv", index_col=0, parse_dates=True).ret; line("both $25,000 without its best year", x[x.index.year != 2020])
    for n in ("both", "day"):
        x = pd.read_csv(HERE / f"data/r_{n}_25000.csv", index_col=0, parse_dates=True).ret; a = x[x != 0]; print(n, "green days %.1f%% of traded, %.1f%% of all" % (100 * (a > 0).mean(), 100 * (x > 0).mean()), "weeks %.0f%% months %.0f%% quarters %.0f%%" % tuple(100 * ((1 + x).resample(z).prod() > 1).mean() for z in ("W", "ME", "QE")), "worst day %.2f%% on %s" % (100 * x.min(), x.idxmin().date()), "traded days", len(a), "of", len(x), "mean green %.2f%% red %.2f%%" % (100 * a[a > 0].mean(), 100 * a[a < 0].mean()), "beta to QQQ %.2f" % np.polyfit(bh.reindex(x.index).fillna(0), x, 1)[0])
