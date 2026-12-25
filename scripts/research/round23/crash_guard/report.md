# crash_guard: smaller crash losses (25 December 2026)

## Verdict
**One account rule survives: hold both coin books in one netted account on each exchange, and keep half of the crypto money off the exchanges, in Treasury bills. At 2x crypto it lifts the plan from 18.0 to 19.3% a year and cuts the bad-case fall from 34.6 to 31.6%: +2.8 points at the same fall (+2.0 at double costs).**
Everything that changes the positions themselves failed: caps, tilts, stops, crash forecasts, puts.

**The 52% is not what a crash like 10 October 2025 does to these books.** It adds every long at its low of the day to every short at its high of the day. Minute by minute the two books were never more than 0.1% down that day at 1x (1.4% with longs at the low and shorts at the high of the same minute) and closed 2.4% up. A loss near the old figure needs the exchange to take away every short at the worst minute.

## What was measured
41 crash days from March 2020 to November 2026 (`cascades.csv`), 1-minute Binance prices of every coin the books held, all coins on 10 October 2025. No file was missing. Before December 2021 only Flow existed; from then to October 2023 the lean book is a Binance-only stand-in. Figures are % of the crypto money at 1x, both books together.

| | 27 days before Oct 2024, worst | 14 later days, worst | 10 Oct 2025 |
|---|---|---|---|
| Every coin at its own worst price at once, books added up (round 22's reading) | 17.6 | 25.7 | 25.7 |
| The same, netted in one account | 17.4 | 21.3 | 21.3 |
| Every short taken away at the worst minute, longs kept, deepest mark | 16.9 | 19.8 | 19.8 |
| Real path, minute closes | 3.3 | 1.5 | 0.1 |

- The crash of 10 October put on the netted book of any day from July 2025 to January 2026: 22.7% (18.5 to 26.7) at worst prices at once, 20.3% with all shorts lost, 1.0% on the real path.
- Exchange mark prices give the same as last prices (20.9 / 19.5 / 0.1%).

## The rule
1. On each of the two exchanges, one account holds Flow plus Lean, added up coin by coin. No exchange holds only longs or only shorts.
2. Half of the crypto money stands on the exchanges, a quarter on each. The other half is in Treasury bills at the broker. Move money when a balance is more than 25% away from its target.
3. No stop orders. If the exchange takes shorts away, keep the longs until the next normal rebalance.

| Planned a year / bad-case fall / chance of losing half | 1x | 2x | 2.5x |
|---|---|---|---|
| Round 22's account | 13.3 / 25.0 / 0.0% | 18.0 / 34.5 / 0.3% | 20.4 / 40.5 / 1.1% |
| Netting only | 13.4 / 24.3 / 0.0% | 18.5 / 32.2 / 0.2% | |
| Half off only | 13.6 / 23.1 / 0.0% | 18.6 / 33.1 / 0.2% | |
| **Both, half in bills at 3.6%** | **14.3 / 21.9 / 0.0%** | **19.4 / 31.6 / 0.2%** | **22.2 / 34.5 / 0.3%** |
| The rule with a crash every 5 years (without it) | 13.0 / 25.6 (11.8 / 28.6) | 16.8 / 37.0 (15.1 / 40.6) | 19.3 / 40.2 (16.6 / 46.8) |

- **Added at the same fall**, ten pairs of random draws: +2.4 (2.3 to 2.6) at 1x, +2.8 (2.6 to 3.0) at 2x. Without the interest +1.7 and +2.1. At double costs +1.6 and +2.0. These ranges are simulation noise only, not doubt about the crash assumption.
- **2.5x with the rule has the bad case of today's 2x** and plans 22.1%, +4.1. That is more borrowing with a capped loss, not a better edge: if the edge is half of planned, 10.0% against 7.9%.
- **How half was chosen.** Before October 2024 the most the netted book ever needed at 2x, with every short lost, was 37% of the crypto money; a third on top gives half. The later days needed 45% at most (10 October 2025), so half held and 40% would not have. I knew October 2025 when I set the margin of a third.
- **Survival:** at 2x with half on the exchanges, no liquidation on any of 214 days times 30 minutes. At 2.5x 6% of days have a minute that liquidates, at 3x 62%.
- **Top-ups, 2022 to 2026:** 1.8 transfers a year at 2x, no liquidation even when money takes five days. With 30% on the exchange it was liquidated once with one-day transfers, three times with three-day ones.

Tested returns hardly move, because the rule changes the bad case and not the daily result (calendar years 2022 to 2026, November 2026 last; the menu of books was chosen with these years in view):

| | A year | Sharpe | Worst fall | Double costs | Without 2025 | 2022, 23, 24, 25, 26 |
|---|---|---|---|---|---|---|
| 1x with the rule | 45.4% | 4.19 | 8.5% | 36.8% | 31.9% | +19 +30 +35 +113 +42 |
| 2x with the rule | 62.1% | 4.12 | 9.5% | 50.4% | 45.6% | +21 +38 +50 +147 +75 |
| 2x without | 61.1% | 4.07 | 9.6% | 49.4% | 44.7% | +20 +37 +49 +145 +74 |

## What failed (planned points added at the same bad-case fall, 2x, netted book as the base)
| Idea | Result |
|---|---|
| Cap per coin, 0.5 to 3% | -0.8 to -20. With the money moved to other coins, caps of 1% and more make the crash loss larger (x1.02 to 1.09), with the money left idle the return falls more than the risk |
| Weights by volatility or age (crash beta) | 0.2 at best, -12 at worst |
| No young or thin coins | best of 50 weight rules: no longs listed under 60 days, +0.8. Noise |
| Smaller long leg (a standing short) x0.9 / 0.8 / 0.7 | +0.3 / -0.7 / -1.8 |
| Half or no size when a crash looks near, 13 states | -1 to -22. Funding stood high before the early crashes (63rd percentile) and low before the later ones (41st). Open interest over volume and dispersion point the right way in both halves, but those days also pay best |
| Stop orders at 10, 20, 30, 50% | the mean crash day, 0.7% up without stops, ended worse at every level (0.6% down with 10%, 0.2 to 0.3% up with 30 or 50%, later days). On 10 October a 50% stop turned +2.4% into -3.9%; a 10% stop did better that day (+4.1%) |
| Selling the longs after losing the shorts | 5 to 15 minutes later: up to 9.6 to 14.3% lost for good at the worst minute. Keeping them: 5.8% |
| Bitcoin puts, 7 days, 10% under | cost 5.1% of the crypto money a year (priced by formula), worth 4.0% on 10 October |
| Three or four exchanges | +0.1 to +0.6. Not worth the work |
| Both books traded at one hour in one account | same return, positions 13% smaller, about +1.6 a year at double costs. Fine as the way to net |

Depth of the order book as a signal was not tested: the depth files on disk cover too few coins and days. Crash Net was not retested as a hedge: it buys in the crash and stood 53% down inside 10 October.

## What could break it
- **The gain is arithmetic on an assumed crash**, one in ten years at the worst prices. No backtest can show it. Read by the real minute path, today's account already plans 20.2% with a 24.9% bad case, and the rule adds less in the fall and the same in interest.
- A crash worse than October 2025 with all shorts lost liquidates half the crypto money. Then the other half is safe, which is the point.
- Less money on the exchange means higher leverage there (about 4 times at 2x), and exchanges take shorts from high-leverage accounts first.
- Upkeep margin is set at 3% of positions by judgement. Transfers between broker and exchange depend on Rassam's bank; bill interest 3.6% is an assumption. Prices of coins held on Gate or OKX are Binance's.
- The Mac or the exchange can be offline in a crash. The rule needs nothing done in those minutes.

**Tier: WIN as an account rule**, with the reservation above. It is not a new source of return: same bets as the six books (nearest file: the richest Green Days account, 0.64 daily, 0.68 weekly).
**Live source:** the books' own weights and Binance's free mark prices and margin tables.
**Keep** on 31 March 2027 if, on paper at 2x, the money needed on the real path stays under 25% of the crypto money, netted positions average at most 0.92 of the two books added up, and at most 2 top-ups were needed. **Drop** on the first day a balance falls under twice the upkeep margin, or if a real transfer cannot arrive within five days.

## Files
Through `run.sh`, in order: `b1 b2 s2 c1 f1` (prices, weights, cascades, minutes), `s1 e1 e2 e3 e4 e5` (losses, money needed, stops), `b4 s3 r1 r2 r3 puts` (rules), `p1 p2 p3 p4 fin trials`. 541 versions in `trials.csv`. `data/` holds 2.7 GB and is not in git; `p15_*.npy` can be deleted and rebuilt in a minute.
