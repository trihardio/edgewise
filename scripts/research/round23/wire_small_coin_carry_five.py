"""Small Coin Carry, best five versions: the yearly picks, the days after the lab's panel, the test's fixture, and the live code against the review.

From the project folder: .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round23/wire_small_coin_carry_five.py <what>
  days     read the daily bars, funding and T-bills from 28 November 2026 to yesterday, as the live account reads them (about 12 minutes)
  picks    rank the 72 versions for 2026 and 2027 and write config/round23/small_coin_carry_five.json. On 1 January, after 00:05 UTC: days, then picks
  fixture  tests/fixtures/round23/small_coin_carry_five.json: the reviewer's engine on the coins and days of round 20's fixture
  parity A B  the live module over all coins from day A to day B, against the reviewer's engine

The ranking is the reviewer's (cx_a.py): mean return over T-bills on all earlier days from 2020, each version alone in its own account, ties by the order of
the 72. Days after the panel have no open: the close before stands in for it, the same moment in a market that never shuts.
"""
import copy
import json
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE / "review_all_versions"), str(ROOT / "tests"), str(ROOT / "src")]
import cx

SPOT, PERP = {"spot": "binance", "gs": "gate", "bs": "bybit"}, {"bn": "binance", "by": "bybit", "hl": "hyperliquid"}
DAYS, CONFIG = HERE / "results/small_coin_carry_days.pkl", ROOT / "config/round23/small_coin_carry_five.json"
rule = lambda v: {"n": int(v[0]), "slots": int(v[1]), "hold": int(v[2]), "leave": float(v[3]), "swap": bool(v[4])}
setting = lambda r: (r["n"], r["slots"], r["hold"], r["leave"], r["swap"])


def again(ask, times=4):
    """One dropped answer among a thousand must not lose ten minutes of reading."""
    for i in range(times):
        try:
            return ask()
        except (RuntimeError, OSError) as e:
            if i == times - 1:
                raise
            print("again:", str(e)[:100], flush=True)
            time.sleep(20)


def read_days():
    """{(venue, field): days x coins} from 28 November 2026 on, of the coins of the panel that trade now."""
    from lemma.forwardtest import crash_net as cn
    from lemma.forwardtest import small_coin_carry as sc
    from lemma.quant import rates
    now, out = time.time(), {}
    first, today = pd.Timestamp("2026-11-28", tz="UTC"), int(now // sc.DAY)
    start = int(first.timestamp()) // sc.DAY
    spot, perp = sc.market(*sc.listed())
    for names, table, days, fields in ((SPOT, spot, sc.spot_days, "cq"), (PERP, perp, sc.perp_days, "hcq")):
        for v, venue in names.items():
            coins = {c: x for c, x in table[venue].items() if c in cx.raw[v, "o"].columns}
            got = again(lambda coins=coins, venue=venue, days=days: cn.every(lambda s: days(venue, coins[s]["sym"], start), sorted(coins),
                                                                                                    f"{venue} bars"))
            for i, f in enumerate(fields):
                out[v, f] = pd.DataFrame({c: {d: r[i] / (1 if f == "q" else coins[c]["m"]) for d, r in rows.items() if d < today} for c, rows in got.items()})
            if names is PERP:
                paid = again(lambda coins=coins, venue=venue: sc.stamps(venue, [x["sym"] for x in coins.values()], start * sc.DAY + 60, now))
                out[v, "f"] = pd.DataFrame({c: pd.Series({t: r for t, r in paid[x["sym"]]}, dtype=float).groupby(lambda t: (t - 60) // sc.DAY).sum()
                                            for c, x in coins.items()}).loc[lambda x: x.index < today]
            print(venue, len(coins), "coins", round(time.time() - now), "s", flush=True)
    b = rates.fetch(("bill-rates", "daily_treasury_bill_rates"), years=2, today=date.today())["13 WEEKS COUPON EQUIVALENT"].dropna()
    for k, x in out.items():
        out[k] = x.set_axis(pd.to_datetime(x.index.astype("int64") * sc.DAY, unit="s", utc=True)).sort_index()
    pd.to_pickle(out | {"bill": pd.Series(b.to_numpy(), pd.DatetimeIndex(b.index))}, DAYS)
    for k, x in out.items():
        old = cx.raw[k].reindex(index=x.index, columns=x.columns)
        gap = ((x - old) if k[1] == "f" else (x / old - 1)).loc[:"2026-12-19"].abs().stack()
        print(k, x.shape, "against the panel to 19 December: filled", int((x.loc[:"2026-12-19"].notna() & old.loc[:"2026-12-19"].isna()).sum().sum()), "cells, both have", len(gap),
              "middle gap", f"{gap.median():.1e}", "over 1%:", int((gap > 0.01).sum()))


def extend():
    """Puts the days of `days` behind the reviewer's panel and into its hole: from 1 to 20 December 2026 it has only the coins that round 20 traded.
    Returns the day after the last one."""
    new = pd.read_pickle(DAYS)
    bill = new.pop("bill")
    end = max(x.index[-1] for x in new.values()) + pd.Timedelta(days=1)          # its open is the last close: the day the books are marked
    days = pd.date_range(cx.DAYS[0], end)
    for v in (*SPOT, *PERP):
        full = {f: cx.raw[v, f].loc[:"2026-12-20"].combine_first(new[v, f]) for f in ("cq" if v in SPOT else "hcfq")}
        full["o"] = cx.raw[v, "o"].loc[:"2026-12-20"].combine_first(full["c"].loc["2026-11-28":].shift(1, freq="D"))
        for f, x in full.items():
            cx.A[v, f] = x.reindex(index=days, columns=cx.COINS).to_numpy()
        cx.A[v, "m"] = pd.DataFrame(cx.A[v, "q"]).rolling(30, min_periods=20).median().shift(1).to_numpy()
    b = cx.t[cx.t.index < "2026-12-19"]
    b = pd.concat([b, bill.set_axis(bill.index.tz_localize("UTC") if bill.index.tz is None else bill.index).loc[b.index[-1] + pd.Timedelta(days=1):]])
    cx.TB = b.shift(1).reindex(days, method="ffill").to_numpy() / 36500
    cx.DAYS = days
    cx.PRE.clear()
    return end


def picks():
    end = extend() if DAYS.exists() else pd.Timestamp("2026-12-21", tz="UTC")
    known = lambda y: min(end, pd.Timestamp(f"{y}-01-01", tz="UTC"))
    t, out, note = time.time(), {}, {}
    G = pd.DataFrame({v: cx.account({y: [v] for y in range(2020, 2028)}, "2020-01-01", str(end.date())) for v in cx.SETTINGS})
    over = G.sub(pd.Series(cx.TB, cx.DAYS).reindex(G.index), axis=0)
    ref = pd.read_pickle(HERE / "review_all_versions/data/grid_1_0.pkl")
    print("grid", G.shape, round(time.time() - t), "s; largest gap to the reviewer's to November:", float((G - ref).loc[:"2026-11-29"].abs().max().max()))
    top = {y: list(x.index[:5]) for y in range(2021, 2028) for x in [over[over.index.year < y].mean().sort_values(ascending=False, kind="stable")]}
    for n in (5, 1):
        r = cx.account({y: v[:n] for y, v in top.items()}, "2021-01-01", str(min(end, pd.Timestamp("2026-12-21", tz="UTC")).date()))
        print("best", n, "to 20 December, with the hole filled:", cx.stats(r), "December", round(100 * float((1 + r["2026-12"]).prod()) - 100, 2))
    for y in (2026, 2027):
        x = over[over.index < known(y)]
        mean = (x.mean() * 36500).sort_values(ascending=False, kind="stable")
        sharpe = (x.mean() / x.std() * 365 ** 0.5).sort_values(ascending=False, kind="stable")
        out[str(y)], note[str(y)] = [rule(v) for v in mean.index[:5]], str(x.index[-1].date())
        print(y, "on data to", note[str(y)], "\n  mean over bills, % a year:", {v: round(float(mean[v]), 2) for v in mean.index[:8]},
              "\n  by Sharpe instead:", {v: round(float(sharpe[v]), 2) for v in sharpe.index[:5]})
    CONFIG.write_text(json.dumps({
        "about": "Small Coin Carry, best five versions, round 23. picks: the five of each year with the best mean return over T-bills on all days before it from "
                 "2020, among the 72 of the review (review_all_versions/cx.py), made by scripts/research/round23/wire_small_coin_carry_five.py. n: days of the "
                 "long funding mean; slots: places; hold: days a new pair must pay for; leave: leave under this many T-bill costs; swap: trade the weakest pair "
                 "for a better one. data_to: the last day the ranking knew; the pick of 2027 is made again on 1 January 2027.",
        "data_to": note, "picks": out}, indent=1) + "\n", encoding="utf-8")


def play(p, start, end):
    """The live module's account after each look, from one panel of real days."""
    import pytest

    from lemma.forwardtest import small_coin_carry_five as five
    with pytest.MonkeyPatch.context() as m:
        m.setattr(five.sc, "perp_days", lambda v, sym, a: p.rows(p.perp[v], "hcq", sym, a))
        m.setattr(five.sc, "spot_days", lambda v, sym, a: p.rows(p.spot[v], "cq", sym, a))
        m.setattr(five.sc, "stamps", p.stamps)
        L, out = copy.deepcopy(five.sc.BLANK), {}
        for day in range(start, end + 1):
            now, rate = p.now(day), p.m["rates"][day - p.m["first"]]
            spot, perp = p.market()
            rules = p.m["plan"][pd.Timestamp(day, unit="D").year]
            five.apply(L, spot, perp, five.find(spot, perp, L["pairs"], rules, rate, now, L["last"] or now), rules, rate, now)
            out[pd.Timestamp(day, unit="D", tz="UTC")] = L["equity"] / 100_000
    return pd.Series(out), L


def ranking():
    G = pd.read_pickle(HERE / "review_all_versions/data/grid_1_0.pkl")
    tb = pd.Series(cx.TB, cx.DAYS).reindex(G.index)
    return {y: list(G[G.index.year < y].sub(tb[G.index.year < y], axis=0).mean().sort_values(ascending=False, kind="stable").index[:5]) for y in range(2021, 2028)}


def parity(a, b):
    import test_small_coin_carry as T
    plan = ranking()
    p = T.Panel.__new__(T.Panel)
    p.m = {"first": int(cx.DAYS[0].timestamp()) // 86_400, "rates": cx.TB, "plan": {y: [rule(v) for v in x] for y, x in plan.items()}}
    p.t, p.col = 0, {c: i for i, c in enumerate(cx.COINS)}
    p.spot = {n: {f: cx.A[v, f] for f in "ocq"} for v, n in SPOT.items()}
    p.perp = {n: {f: cx.A[v, f] for f in "ohcfq"} for v, n in PERP.items()}
    day = lambda x: int(pd.Timestamp(x, tz="UTC").timestamp()) // 86_400
    t = time.time()
    live, L = play(p, day(a), day(b))
    print("live code", round(time.time() - t), "s,", len(L["trades"]), "pairs closed", pd.Series([x["why"] for x in L["trades"]]).value_counts().to_dict())
    for dead in ("close", "prev"):
        want = (1 + cx.account(plan, a, b, dead=dead)).cumprod().iloc[:-1]        # his last day pays to close everything
        got = live.shift(-1).reindex(want.index)
        r, w = got.pct_change().dropna(), want.pct_change().dropna()
        gap = (r - w).abs()
        print(f"{a} to {b}, reviewer dead={dead}: live {100 * got.iloc[-1] - 100:.3f}%, reviewer {100 * want.iloc[-1] - 100:.3f}%, daily correlation {r.corr(w):.6f},",
              "worst day apart", gap.idxmax().date(), f"{100 * gap.max():.4f} points; days over 0.001 points: {int((gap > 1e-5).sum())} of {len(gap)}")
        for d in gap[gap > 1e-5].index[:12] if dead == "close" else []:
            print("  apart on", d.date(), f"{100 * (r[d] - w[d]):+.4f} points; closed at that look:",
                  [(x["symbol"], x["spot"], x["perp"], round(x["pnl"], 1)) for x in L["trades"]
                   if x["why"] == "a leg stopped trading" and int(x["closed"] // 86_400) == int(d.timestamp() // 86_400) + 1])


def fixture():
    """The reviewer's engine on the same arrays the test reads, so that the test needs no copy of them."""
    import test_small_coin_carry as T
    plan, out = ranking(), []
    for m in T.META:
        p = T.Panel(m)
        cx.COINS, cx.DAYS = m["coins"], pd.date_range(pd.Timestamp(m["first"], unit="D", tz="UTC"), periods=len(m["rates"]))
        cx.TB, cx.MAJ = np.array(m["rates"]), np.array([c in T.sc.MAJORS for c in m["coins"]])
        cx.A = {(v, f): p.spot[n][f] for v, n in SPOT.items() for f in "ocq"} | {(v, f): p.perp[n][f] for v, n in PERP.items() for f in "ohcfq"}
        for v in (*SPOT, *PERP):
            cx.A[v, "m"] = pd.DataFrame(cx.A[v, "q"]).rolling(30, min_periods=20).median().shift(1).to_numpy()
        cx.PRE.clear()
        a, b = (str(pd.Timestamp(m[k], unit="D").date()) for k in ("start", "end"))
        years = sorted({pd.Timestamp(m[k], unit="D").year for k in ("start", "end")})
        log = []
        r = {d: cx.account(plan, a, b, dead=d, log=log) for d in ("close", "prev")}
        print(m["key"], "gone", {(str(x[0].date()), x[1], x[2], x[3]) for x in log if x[10]}, "forced", sum(x[11] for x in log), "worst gap close to prev", float((r["close"] - r["prev"]).abs().max()))
        out.append({"key": m["key"], "plan": {str(y): [rule(v) for v in plan[y]] for y in years}, "growth": [round(float(x), 12) for x in (1 + r["close"]).cumprod()[:-1]]})
    f = ROOT / "tests/fixtures/round23/small_coin_carry_five.json"
    f.write_text(json.dumps(out) + "\n", encoding="utf-8")


if __name__ == "__main__":
    {"days": read_days, "picks": picks, "fixture": fixture, "parity": parity}[sys.argv[1]](*sys.argv[2:])
