"""The report's table, read from data/*.txt so that no figure is typed by hand."""
import json
from pathlib import Path

D = Path(__file__).resolve().parent / "data"


def got(f, start, nth=0):
    x = [y for y in (D / f"{f}.txt").read_text(encoding="utf-8").splitlines() if y.startswith(start) and '{"cagr"' in y]
    return json.loads(x[nth][x[nth].index('{"cagr"'):])


ROWS = [("**Crash Net, the 12 on paper**", "pots", "crash_net", "12, place free a bar later (live): mean", "12, place free a bar later (live): ONE", 0),
        ("Crash Net, all 384 (delivered file)", "pots", "crash_net", "384, delivered file: mean", "384, delivered file: ONE", 0),
        ("**Coin Pick Book, 2022 to 2025**", "pots", "coin_pick", "delivered file", "ONE ACCOUNT, opposite", 0),
        ("Big Money Lean with the list, 2024 on *", "resize", "lean_old", "with the list: resized", "with the list: ONE", 0),
        ("Leveraged Engine A, 2016 on *", "resize", "engine_a", "from 2016: resized", "from 2016: ONE ACCOUNT, back", 0),
        ("Filing Drift as on paper, hedged *", "pots", "filing", "hedged: mean", "hedged: ONE", 1),
        ("Filing Drift, fresh news, hedged", "pots", "filing", "hedged: mean", "hedged: ONE", 0),
        ("Report Week, hedged", "pots", "week_insider", "Report Week: mean", "Report Week: ONE", 0),
        ("Insider Scorecard, evening, 2024 to March 2026", "pots", "week_insider", "Insider evening: mean", "Insider evening: ONE", 0),
        ("Overlooked Results, hedged", "pots", "overlooked", "hedged: mean", "hedged: ONE", 0),
        ("New Three (15 accounts evened out each January)", "pots", "new_three", "mean of pots", "pots evened", 0),
        ("Commodity Mix, no curve, 1995 on", "resize", "commodities", "Commodity Mix: resized", "Commodity Mix: ONE", 0),
        ("China Commodity Ranks", "resize", "commodities", "China ranks: resized", "China ranks: ONE", 0),
        ("**TruEV Early Bird, June to December 2026**", "stake", "screen", "TruEV: result", "TruEV: ONE", 0)]
for name, why, f, a, b, nth in ROWS:
    o, w = got(f, a, nth), got(f, b, nth)
    s = lambda d: f"{d['cagr']:.1f} / {d['sharpe']:.2f} / {d['dd']:.1f}"
    y = " | ".join(f"{o['yr'][str(q)]:.0f}, {w['yr'][str(q)]:.0f}" if str(q) in o["yr"] else "" for q in range(2021, 2027))
    print(f"| {name} | {why} | {s(o)} | {s(w)} | {y} |")
