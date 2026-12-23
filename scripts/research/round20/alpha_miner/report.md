# Lab alpha_miner, round 20: the computer invents the rules (2026-12-23)

**In short:** blind search works on crypto and fails on IDX. The computer found the edge that round 19 found by hand, so the good book is mostly a second copy of what is already on paper.
1. **Miner All (WIN, but adds almost nothing new).** Rolling 2022 to November 2026: **+31.6% a year at 1x, Sharpe 2.06, worst fall 8.6%.** After removing what round 19's four coin
   books already explain, 4.8% a year is left (t 0.95). In an equal-risk mix with them the Sharpe goes from 2.91 to 2.95.
2. **Miner New (MOONSHOT, thin).** The same search with flow, funding and premium data removed: **+11.1% a year, Sharpe 0.84, worst fall 10.3%.** Not correlated with Flow, but the proof is weak (weekly t 1.85).
3. **IDX: DEAD.** The votes pick better stocks than chance, but the accounts made 5-10% a year; the falls were 15% (cash allowed) to 70%.

## What was built
- `am.c` + `am.py`: a formula machine. 38 daily facts a coin (price, range, taker flow by session, funding, premium, open interest, long/short ratios, spot share, size, age),
  9 market states, operators such as rank, change, z-score, rolling correlation, decay, neutralise, gate, switch on a market state. Dead coins included, 150 most traded coins a day.
- **Rule:** draw 3,000 random formulas (one "bag"). Each January, on weeks before that January only, rank them by (gross - 0.2 x cost) / volatility and take the best 40, 100 and 300 that correlate
  under 0.6 with each other. Weight = sign / own volatility. Average the three lists, then average all bags (8 for All, 14 for New). Total gross about 1x, half long, half short.
  Trade at 00:00 UTC, only coins more than 0.1-0.4% of equity off target. That band is also chosen each January from the years already traded.
- Costs: 0.05% + 0.02% a side for majors, 0.05% + 0.10% for the rest, real funding.

## Rolling years (1x, after costs)
| | 2022 | 2023 | 2024 | 2025 | 2026 to Nov | a year | Sharpe | fall | 2x cost | without best year |
|---|---|---|---|---|---|---|---|---|---|---|
| Miner All | +1 | +14 | +66 | +47 | +38 | +31.6 | 2.06 | 8.6 | +20.7 | +24.1 |
| Miner New | -9 | +9 | +17 | +31 | +10 | +11.1 | 0.84 | 10.3 | +7.1 | +6.5 |

- December 1-21, 2026, never read by the search: All +0.05%, New +0.4%, while the average coin lost 13.8%.
- Leverage on All: 2x = +70% a year, fall 17%. 3x = +116%, fall 24%, chance of losing half in five years under 0.1%. On New: 2x = +21%, fall 20%; 3x = +30%, fall 29%, chance of half 4%.
- A day late (fixed 0.2% band): All +24%, New +11%.

## Luck checks
- **The whole search on shuffled coins, 32 times:** Sharpe -0.4 on average, best 0.00. Real bags: All 1.36 to 1.93 (all 8 positive), New 0.16 to 0.98 (all 14 positive).
- Same trades in random coins: -8% (All) and -7% (New) a year. Coins held at the same volatility: BTC +4.0%, average coin -4.5%.
- Independent evidence: 5 January choices, 258 weeks, 1,795 days. Weekly t: All 4.3, New 1.85.
- Scrambling every fact after 1 July 2025 changes no weight on that day. Prices match the app's own candles on 266 coins.

## Sameness (`same.py`)
All: 0.61 with the ML average (fixed-band version), 0.49 with Flow machine: under the 0.7 line, but 17 one-line factors explain 60% of it. It leans on funding, premium, number of buys and taker flow.
New: 0.33 at most (ML chooser), 0.0 with Flow. It leans on small, illiquid coins (0.35) and after 17 simple factors 4.5% a year is left (t 0.95).

## What did not work
- **Evolution.** Breeding 2,000 better formulas a year gave Sharpe 1.47 against 1.59 for plain random search (5 bags). It fits the past harder and earns less later.
- **A bigger bag.** 12,000 formulas were no better than 3,000. Averaging separate bags did help (single bags 1.53 on average, together 1.8 to 2.1).
- **Two years of history** instead of all: Sharpe 1.1-1.55 against 1.8-2.0. Choosing monthly instead of yearly: no change.
- **Few coins.** 5 a side made +43 to +56% a year with a 40% fall; the wide book at 2x beats it.
- **IDX, 24,000 formulas, 2010-2026.** Before costs Sharpe 1.4-2.1, after costs -0.7. As one account: +8 to +10% a year, falls of 42-70%; with cash allowed +5.4% plus interest, fall 15%.
  Random picks lost 2-4% a year, so the votes hold information, but the IDX Vote Book (43% a year) is far better. Years before 2020 hold survivors only and flatter this.

## What could break it
- The menu of facts was written after round 19 showed that flow and funding matter. The search was blind; the menu was not.
- Procedure settings (0.2 cost weight, list sizes, 5-day start) were set while looking at 2022-2026. Settings tried after that ranged from Sharpe 1.4 to 2.1 for All.
- New: fresh seeds were weaker (0.53 on average) than the first six bags (0.69). At 3x costs the fixed-band version makes 2%.
- 2024 and 2025 made most of the money in both.

## Live source
Binance public futures and spot data: hourly candles with taker volume, funding, premium index, open interest and long/short ratios. The ratio history covers only 30 days, so it must be stored daily. Free.
One bag takes about 25 seconds, so a day's update is 4 to 6 minutes on the Mac.

## Count
About 420 account and picking versions (`trials.csv`, plus about 55 formula-level mixes in `s2.py` that were printed, not logged) and 42 shuffled runs; 100,000 random formulas and 50,000 bred ones scored.

## Run it
`build_crypto.py`, then `s1.py 1 12000 10`, `s1.py 12 12000 10`, `s1.py 2 8000 10 150 new`, `s1.py 11 12000 10 150 new`, `s1.py 31 12000 1 150 new`, `s1.py 32 12000 1 150 new`, `run_bags.sh`, `nest.py all`, `nest.py new`, `facts.py`.
Files: `returns_miner_all.csv`, `returns_miner_new.csv` (to 21 December 2026).
