"""Score the staged average-down plans of five CreepyStocks PDFs (cut-offs 19 Oct to 2 Nov 2026) against prices.

Run:  PYTHONPATH=src .venv/bin/python scripts/research/avgdown_scorecard.py [--json out.json]
Note: vault/30-Research/2026-12-04 Scorecard of the average-down plans.md holds the reading of the results.

What is compared, per plan (27 plans, 26 stocks, OBMD twice):
  PLAN   the PDF's own staged adds. A stage is bought at the close of the session its trigger fires. A close below
         the plan's cancel level after the first fill sells every tranche at that close. Otherwise tranches are
         marked at the last close. Each stage needs the stage before it, in a later session.
  GATED  PLAN, but a stage also needs the IHSG to close at or above the PDF's index gate that session.
  BLIND  the whole budget bought at the open of the first session after the cut-off ("it is cheap, add now"),
         same cancel rule. The control the PDFs argue against.
Trigger readings (mine, written before the run; the PDFs give words, not code):
  above L        close > L. A zone "A to B" uses B, the whole zone reclaimed.
  reclaim L,h    a close > L, then the next session closes >= h (h = L when the PDF names no retest zone): the
                 level "holds on a retest". Filled at that second close.
  retest lo,hi   a session trades into the zone (low <= hi) and closes at or above lo and not below its open.
  either a,b     whichever fires first.
Not readable from price bars, so not applied: Bandar Volume and Accumulation/Distribution (a paid TradingView
script), "volume is not shrinking", "spread is fair". Tahap 4's volume rule (1.2 x the 20-session average) is
printed for the stage-1 day but does not block the fill.
Prices are rescaled to the share basis of the cut-off date like call_scorecard.py (screen prices as quoted). Costs:
0.3% a side. Returns are on money put in. No lookahead: a trigger reads only the bar it fires on and the one before.
"""
from __future__ import annotations

import json
import sys

import pandas as pd

from edgewise.portfolio.average_down import fires
from edgewise.research import stock

SIDE = 0.3  # % cost on each buy and each sell


def above(level):
    return ("above", level)


def reclaim(level, hold=None):
    return ("reclaim", level, level if hold is None else hold)


def retest(lo, hi):
    return ("retest", lo, hi)


def either(a, b):
    return ("either", a, b)


# doc → (cut-off date, IHSG gate). Gate = the index level the PDF needs before new money goes in.
DOCS = {"R": ("2026-10-19", 5058.93), "T2": ("2026-10-20", 5301.74), "T3": ("2026-10-23", 5301.74), "T4": ("2026-11-02", 5058.93)}
# (doc, ticker, the PDF's status, [(% of the add budget, trigger)...], cancel on a close below)
PLANS = [
    ("R", "BBNI", "candidate 1", [(20, above(3000)), (30, reclaim(3200)), (25, above(3402))], 2830),
    ("R", "PGEO", "candidate 2", [(15, reclaim(840, 820)), (25, above(880)), (25, above(1035))], 800),
    ("R", "ADRO", "watchlist", [(15, above(2410)), (25, above(2578))], 2140),
    ("R", "SSIA", "no add", [(10, reclaim(1250)), (20, above(1570))], 1080),
    ("T2", "AMMN", "priority 1", [(20, retest(3500, 3720)), (25, reclaim(3980)), (25, above(4458))], 3360),
    ("T2", "BRPT", "priority 2", [(15, retest(1365, 1419)), (25, above(1630)), (25, reclaim(1625))], 1220),
    ("T2", "ALII", "priority 3", [(20, retest(600, 625)), (25, above(694)), (25, above(765))], 535),
    ("T2", "BUMI", "conditional", [(15, reclaim(157)), (20, above(169)), (25, above(188))], 126),
    ("T2", "INET", "waiting", [(10, reclaim(192)), (20, above(226)), (25, above(253))], 162),
    ("T2", "OBMD", "waiting", [(10, reclaim(189)), (20, above(220)), (25, above(260))], 155),
    ("T2", "BRMS", "no add", [(10, reclaim(500)), (20, above(574)), (25, above(670))], 406),
    ("T3", "JARR", "ready", [(20, either(above(2580), retest(2390, 2490))), (25, above(2960)), (22.5, above(3140))], 2390),
    ("T3", "RAJA", "ready", [(20, either(above(520), retest(476, 500))), (22.5, above(625)), (22.5, above(712))], 426),
    ("T3", "DEWA", "near trigger", [(15, reclaim(276, 258)), (20, above(332)), (22.5, above(368))], 246),
    ("T3", "SRTG", "near trigger", [(15, reclaim(1698)), (22.5, above(1780)), (22.5, above(2260))], 1555),
    ("T3", "KIJA", "waiting", [(15, reclaim(155)), (20, above(171)), (22.5, above(202))], 120),
    ("T3", "PTRO", "waiting", [(15, either(above(3370), retest(2920, 3030))), (20, above(4100)), (22.5, above(4303))], 2920),
    ("T3", "ATAP", "waiting", [(12.5, either(above(515), retest(446, 466))), (20, above(557)), (22.5, above(630))], 420),
    ("T3", "JELI", "no add", [(10, reclaim(368)), (20, above(398)), (22.5, above(481))], 260),
    ("T4", "DKFT", "ready", [(20, either(above(680), retest(639, 659))), (25, above(725)), (22.5, above(865))], 610),
    ("T4", "ADMR", "near trigger", [(17.5, reclaim(1355, 1305)), (25, above(1495)), (22.5, above(1700))], 1075),
    ("T4", "TUGU", "near trigger", [(15, reclaim(1260, 1185)), (22.5, above(1429)), (22.5, above(1485))], 1165),
    ("T4", "INOV", "small starter", [(12.5, reclaim(147, 137)), (20, above(170)), (20, above(182))], 137),
    ("T4", "FUTR", "small starter", [(10, reclaim(126, 118)), (20, above(186)), (22.5, above(252))], 106),
    ("T4", "OBMD", "no add", [(10, above(170)), (20, above(184)), (22.5, above(220))], 146),
    ("T4", "SWID", "no add", [(10, above(95)), (20, above(107)), (22.5, above(135))], 75),
    ("T4", "ICON", "no add", [(10, above(106)), (20, above(132)), (22.5, above(153))], 75),
]
READY = {"candidate 1", "candidate 2", "priority 1", "priority 2", "priority 3", "ready"}
NO_ADD = {"no add", "watchlist"}


def frame(ctx, t, pub):
    p = ctx.p
    d = pd.DataFrame({k: p[k][t] for k in ("open", "high", "low", "close", "raw_close", "raw_volume")})
    f = d.close / d.raw_close
    out = d[["open", "high", "low", "close"]] / f.loc[:pd.Timestamp(pub)].iloc[-1]
    out["vol_ratio"] = d.raw_volume / d.raw_volume.rolling(20).mean()  # includes the day itself, like the charts' Volume (20)
    return out.dropna(subset=["close"])


def walk(d, pub, stages, cancel, gate=None, index=None):
    """The staged plan from the session after `pub`. Returns fills [(date, px, pct)], the exit and the cancel date."""
    w = d[d.index > pub]
    fills, prev, out = [], None, None
    for dt, row in w.iterrows():
        if fills and row.close < cancel:
            out = (dt, row.close)
            break
        k = len(fills)
        if k < len(stages) and (not fills or dt > fills[-1][0]):
            # a reclaim's first close must come after the cut-off, so the first session has no `prev`
            ok = fires(stages[k][1], row, prev)
            if ok and gate is not None:
                ok = index.close.loc[:dt].iloc[-1] >= gate
            if ok:
                fills.append((dt, row.close, stages[k][0]))
        prev = row
    return fills, out


def result(d, fills, out):
    """Net % on the money put in, the money put in as % of the budget, and the worst and best close since the first fill."""
    if not fills:
        return None
    last = out[1] if out else d.close.iloc[-1]
    money = sum(pct for _, _, pct in fills)
    net = sum(pct * ((last * (1 - SIDE / 100)) / (px * (1 + SIDE / 100)) - 1) for _, px, pct in fills) / money * 100
    seg = d[(d.index >= fills[0][0]) & (d.index <= (out[0] if out else d.index[-1]))]
    avg = money / sum(pct / px for _, px, pct in fills)
    return {"net": net, "deployed": money, "avg": avg, "mae": (seg.close.min() / avg - 1) * 100, "mfe": (seg.close.max() / avg - 1) * 100}


def blind(d, pub, cancel):
    w = d[d.index > pub]
    px = w.open.iloc[0]
    hit = w[w.close < cancel]
    out = (hit.index[0], hit.close.iloc[0]) if len(hit) else None
    return result(d, [(w.index[0], px, 100)], out), out


def day(x):
    return "-" if x is None else pd.Timestamp(x).strftime("%d %b")


def main() -> None:
    ctx = stock.context()
    index = ctx.index
    end = index.index[-1]
    rows = []
    print(f"prices to {end.date()} · IHSG {index.close.iloc[-1]:.2f} · costs {SIDE}% a side")
    for doc, t, status, stages, cancel in PLANS:
        pub, gate = pd.Timestamp(DOCS[doc][0]), DOCS[doc][1]
        d = frame(ctx, t, pub)
        w = d[d.index > pub]
        flat = int((w.high == w.low).sum())
        fills, out = walk(d, pub, stages, cancel)
        gfills, gout = walk(d, pub, stages, cancel, gate, index)
        plan, gated = result(d, fills, out), result(d, gfills, gout)
        bl, bout = blind(d, pub, cancel)
        hold = (d.close.iloc[-1] / d.close.loc[:pub].iloc[-1] - 1) * 100
        idx = (index.close.iloc[-1] / index.close.loc[:pub].iloc[-1] - 1) * 100
        before = w[w.close < cancel]  # a close under the cancel level at any time after the cut-off
        vr = d.vol_ratio.loc[fills[0][0]] if fills else None
        rows.append({"doc": doc, "ticker": t, "status": status, "cutoff_close": float(d.close.loc[:pub].iloc[-1]), "last": float(d.close.iloc[-1]),
                     "hold": hold, "index": idx, "stages_filled": len(fills), "first_fill": day(fills[0][0]) if fills else None,
                     "plan": plan, "plan_cancelled": day(out[0]) if out else None, "gated": gated, "gated_fills": len(gfills),
                     "blind": bl, "blind_cancelled": day(bout[0]) if bout else None, "broke_cancel": day(before.index[0]) if len(before) else None,
                     "vol_ratio_first_fill": None if vr is None or pd.isna(vr) else float(vr), "flat_bars": flat})
        r = rows[-1]
        f = " ".join(f"S{i + 1}@{px:.0f} {day(dt)}" for i, (dt, px, _) in enumerate(fills)) or "no stage fired"
        print(f"{doc:>2} {t:<5} {status:<13} cut-off {r['cutoff_close']:.0f} last {r['last']:.0f} hold {hold:+.1f}% (IHSG {idx:+.1f}%) | {f}"
              + (f" | cancelled {r['plan_cancelled']}" if out else "")
              + (f" | plan {plan['net']:+.1f}% on {plan['deployed']:.0f}% (worst {plan['mae']:+.1f}%)" if plan else "")
              + (f" | gated {gated['net']:+.1f}% ({len(gfills)} st.)" if gated else " | gated: none")
              + f" | blind {bl['net']:+.1f}%" + (f" (cut {r['blind_cancelled']})" if bout else "")
              + (f" | vol {vr:.2f}x" if vr is not None and not pd.isna(vr) else "") + (f" | {flat} one-price bars" if flat else ""))

    def mean(xs):
        xs = [x for x in xs if x is not None]
        return (sum(xs) / len(xs), len(xs)) if xs else (float("nan"), 0)

    print("\nSUMMARY (net % on the money put in; equal weight per plan)")
    groups = {"all 27": rows, "ready / priority": [r for r in rows if r["status"] in READY],
              "waiting / near / small": [r for r in rows if r["status"] not in READY | NO_ADD], "no add / watchlist": [r for r in rows if r["status"] in NO_ADD]}
    summary = {}
    for name, g in groups.items():
        fired = [r for r in g if r["plan"]]
        p, n = mean([r["plan"]["net"] for r in fired])
        gp, gn = mean([r["gated"]["net"] for r in g if r["gated"]])
        b, _ = mean([r["blind"]["net"] for r in g])
        bf, _ = mean([r["blind"]["net"] for r in fired])  # blind on the same names the plan bought
        h, _ = mean([r["hold"] for r in g])
        # budget view: cash that was never put in earns 0
        pb, _ = mean([(r["plan"]["net"] * r["plan"]["deployed"] / 100) if r["plan"] else 0.0 for r in g])
        summary[name] = {"plans": len(g), "fired": n, "plan_net": p, "plan_wins": sum(r["plan"]["net"] > 0 for r in fired),
                         "plan_cancelled": sum(bool(r["plan_cancelled"]) for r in fired), "gated_fired": gn, "gated_net": gp,
                         "blind_net": b, "blind_net_same_names": bf, "blind_wins": sum(r["blind"]["net"] > 0 for r in g),
                         "blind_cancelled": sum(bool(r["blind_cancelled"]) for r in g), "hold": h, "plan_on_budget": pb}
        s = summary[name]
        print(f"{name:<24} n={s['plans']:>2} | plan fired {n:>2}, wins {s['plan_wins']}, cancelled {s['plan_cancelled']}, mean {p:+.1f}% "
              f"(on whole budget {pb:+.1f}%) | gated fired {gn}, mean {gp:+.1f}% | blind mean {b:+.1f}% (same names {bf:+.1f}%), wins "
              f"{s['blind_wins']}, cut {s['blind_cancelled']} | price since cut-off {h:+.1f}%")
    days = sorted({r["first_fill"] for r in rows if r["first_fill"]})
    print(f"distinct first-fill days: {len(days)} ({', '.join(days)}) · cut-off days: {len(DOCS)}")
    if "--json" in sys.argv:
        with open(sys.argv[sys.argv.index("--json") + 1], "w", encoding="utf-8") as fh:
            json.dump({"end": str(end.date()), "rows": rows, "summary": summary}, fh, indent=1, default=str)


if __name__ == "__main__":
    main()
