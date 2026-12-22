# Round 18, crypto shock lab: report (2026-12-22)

## Verdict
**No shock rule passes. Nothing here should change a live or paper strategy.** Shocks are real and measurable, but trading out of
the way costs as much as it saves. Both finalists failed their one unseen read:

| Finalist | Design | Unseen 2024-26 | Result |
|---|---|---|---|
| A. Flow Book: no new entries for 7 days after a liquidity-loss event | Sharpe 1.88 to 2.30, drawdown 14.0% to 9.6% | Sharpe 1.67 to **1.62**, +29.2% to +25.1% a year, drawdown 11.3% both | **Fails**; only at percentile 57 of random guards |
| B. Listing Decay Short: stop only on a 4-hour close beyond it | +0.264R to +0.379R a trade | +0.206R to **+0.260R**, 39.8R to 50.2R a year | **Fails 1 of 5 items**: Sharpe up 0.14 (needed 0.15) and drawdown worse, 4.2% to 4.8% |

B is a near miss, not a pass. It earns more, but 38 of 549 trades lose more than 1.5R (live rule: 2) and the worst loses 3.78R (1.70R).
Files: `out/guard_design.txt`, `out/guard_sealed.txt`, `out/judge_stops_*.txt`, `out/stops_*.csv`, `FREEZE.md`.

## For Rassam: your six event types
Numbers are from the design years (September 2020 to 2023), before trading costs unless stated. "Book" is the Crypto Flow Book, which
normally earns +0.09% of the account in 24 hours. Leaving the book and coming back costs about 0.35%.

| Event | How often | What happens next | Act on it? |
|---|---|---|---|
| BTC dominance jumps (BTC beats alts sharply in 24h) | 22 a year | Book loses 0.13% in 24h. Alts then beat BTC by 1.5% | No. The loss is smaller than the cost of leaving |
| BTC dominance drops | 16 a year | Book earns 0.50% in 24h | No action needed |
| News: CPI, jobs, Fed | 28 a year | Book loses 0.14% in 24h | No. Stepping aside cut Sharpe from 1.88 to 1.58 |
| News stand-in: sudden BTC drop | 18 a year | Book loses 0.16% in 24h; alts then beat BTC by 1.8% | No. Same cost problem |
| Manipulation: a coin dumps 8%+ in one hour on 10x volume | 41 a year on coins the book was short | That coin rebounds 4.6% in 24h, against the short | Not yet. Covering took Sharpe from 1.88 to 1.99, below our bar |
| Manipulation: a coin pumps 8%+ in one hour | 5 a year on coins the book was short | No clear move against the short | No |
| Stop hunts, on listing shorts | About half the trades hit the stop | A 4-hour close stop avoids some, at the price of bigger losses | No. Near miss above |
| Liquidity sweeps, market-wide, of highs / lows | 46 / 91 a year | After high sweeps the book loses 0.20% in 72h; after low sweeps nothing | No. As an entry on BTC and ETH: nothing left after costs |
| Liquidation cascade down (open interest falls 3% in an hour) | 16 a year | Book loses 0.11% in 24h; alts then beat BTC by 2.0% | No. Most of the rebound came from 2021 |
| Sudden liquidity loss | 20 a year | Book loses 0.41% over 7 days | No. It looked good in design and failed on unseen years |

The two manipulation counts are for the whole design period divided by 3.3 years. Files: `out/map_flow_design.csv`,
`out/overlay_flow_design.csv`, `out/map_snap_design.csv`, `out/coin_events_flow_design.csv`, `out/dump_design.csv`, `out/map_sweep_oi.csv`.

## Is the Flow Book's weakness foreseeable from dominance? No
- 17 signals (dominance, alt and BTC moves over 1 to 90 days, and the book's own month) against the next 1, 7 and 30 days
  (`out/foresee_design.csv`). Best dominance links to the book: 30 days against the next day, t -2.1, and 7 days against the next 7, correlation -0.15, t -2.0. With 51
  pairs tried, one or more of that size is expected by luck. Dominance does not forecast alt rises either (7-day horizon: t between -0.6 and 0.8).
- December 2026 (`out/december.txt`): BTC fell 22.1% to 20 December and alts fell about 8.9%, so dominance fell. On 1 December, dominance had
  already dropped: 90-day figure at percentile 1 since July. In design a falling dominance went, if anything, with a slightly *better* book.
  No liquidity-loss event fired after 15 November, so guard A would not have helped up to 30 November.

## Part 1, protection: what was measured (design)
- **Flow Book, leave for 24h to 7 days, 13 versions.** Events carry information: 11 of 13 beat the 95th percentile of random exits with
  the same days off. After costs only the 7-day liquidity guard clearly beat simply holding (Sharpe 2.08 and 2.04 at half size, base 1.88).
- **Flow Book, block new entries only, 4 versions** (`out/overlay_block_design.csv`): 2.30, 2.01, 1.99, 1.88. The best became finalist A.
- **Listing short** (`out/listing_design.csv`): leaving on an event lost R for 11 of 12 event types; blocking entries after an event lost R
  for 13 of 14 conditions. Switching the stop off for 24h after sweeps helped (+7R on 149 trades), which led to finalist B.
- **Depth guard: dead by the agreed kill rule** (`out/depth_2023.txt`). On days that start with BTC book depth in its lowest tenth, the book
  earned 0.02% against 0.015% on other days. Listing shorts at low depth did better, not worse, on only 4 trades.
- **Gap A inventory** (`out/map_gap_design.csv`): earns less after most shocks (mostly -0.02% to 0.04% in the next 24h against 0.04%), but leaving costs 0.26% to
  0.53%, so no overlay was run.

## Part 2, entries: nothing to trade
- **Sweep confirmed by an open-interest drop** (BTC, ETH, 1m bars): 2 of 96 cells reach twice the 14 bp cost, neither with t above 1.3.
  The open-interest filter does not separate good sweeps from bad ones. Killed at the map.
- **Shock Snapback** (buy the 20 most traded alts, short BTC, 24h after a BTC-led shock), 8 versions (`out/snap2_design.csv`). The combined version: 39 trades
  a year, +0.81% net a trade, +0.25% at 2x costs, PF 1.64. By year +0.20, +2.72, +0.17, +0.18%: it lives on 2021, and without the best 10
  trades it is -0.01%. Not sent to the unseen years, which stay unread for it.

## Against the 1R target
Best candidate, B: +0.260R a trade unseen, 193 trades a year, 50R a year. The live stop: +0.206R, 40R a year. Neither is near 1R.

## Finalists by year, unseen
| | 2024 | 2025 | 2026 | 2x costs |
|---|---|---|---|---|
| Flow Book / with guard A, % | +33.9 / +29.1 | +33.4 / +27.9 | +18.0 / +16.2 | +22.9 / +19.4 a year |
| B, gain in R a trade over the live stop | +0.031 | +0.062 | +0.119 | +0.175R to +0.216R a trade |

## Honesty notes
- 60 versions, the cap (`versions.csv`). Because of the cap, A's neighbours (other thresholds and lengths) were not tested before the read.
- Two bugs of mine, both found by checks. The first depth run lost half the days and ranked missing values as "lowest"; fixed before use. `stops.py`
  booked B's trades on the old version's exit days, so its drawdown column is wrong (it shows an improvement); `judge_stops.py`, written after
  the read, uses each version's own exits. The rule and trades are unchanged. FREEZE.md quotes the wrong design figure: 1.3%, really 1.4%.
- 2024-26 was already spent for both base strategies in round 17. Only the overlays were new to it, and it is now spent for them too.
- 24-hour rebounds after coin dumps cluster: 135 cases sit on 40 days (day-level t -2.7, not -5.9; `out/dump_days.txt`).
- Touch stops are filled half way between the stop and the 15m high; close stops at the next 15m open with doubled slippage.

## Not tested
Depth withdrawal as an entry; per-coin open interest on alts (`metrics` files not downloaded); spoofing (needs full order book data); unscheduled news
(only the volatility stand-in); widening the stop on events; maker fills when leaving the book; any 2024-26 figure for the table above.

## One suggestion to the lead
Change nothing, but log a second, shadow exit for each paper listing short: "4-hour close stop". It is free, and paper is now the only fresh
evidence for it. Decide after 30 closed trades, looking at the size of the worst losses as well as the average.
