---
type: research
status: done
tags: [research, crypto, idx, round-17]
source: claude
updated: 2026-12-22
---
# Strategies round 17 (2026-12-22)

Rassam: "find out why this strategy won't work ... why won't a confluence or a gate work, and how can you tackle that
problem ... turn that into profitable strategies, a profitable automation bot". Decision: D-208. Files:
`scripts/research/round17/` (`BRIEF.md`, `STATE.md`, one folder a lab, each with `report.md`).

## Answer
One new strategy holds on years it was not built on: [[Crypto Flow Book]] (Sharpe 1.67, +29.2% a year, 11.3% drawdown on
2024-26 after costs). One existing strategy holds again: [[Crypto Listing Decay Short]], untuned. Two others fail their
one unseen read: the IDX Leaders Book and the crypto Crowded Flush.

## Why the paper results did not match the backtests
The bot was barely trading the strategies. Of 304 closed paper trades to 2026-12-21: 217 were limit plans with no
strategy behind them, 44 came from the ICT Sweep rule (grade D, since deleted, -13.5R), and 21 of the 22 IDX trades were
near-misses whose entry never fired. None was a fired entry of a strategy at `forward-testing` today.

## Why the confluences fail
- **They predict the rank, not the money.** Volatility, one-day spikes and short-term momentum rank coins strongly in every
  design year, but the mean spread is about zero. The win rate goes up and one coin that multiplies takes it back.
- **Fast signals are smaller than their cost.** Hourly facts move 0.03% to 0.09% a pair and cost 0.21% to 0.47%. On IDX a
  round trip costs about 1.4% and no fact held 1 to 5 sessions beats the average stock by more than 0.7%.
- **Tuning fits the past.** Five passes on the listing short gained on old data and lost on new data (+7.47% a year
  against +7.72% untuned).

## Labs
| Lab | Result |
|---|---|
| Crypto daily, long and short | Flow Book passed its frozen rule; blind rebuild agrees (Sharpe 1.72); on paper |
| Listing Decay Short, final read 2024-07 to 2026-11 | Original: 426 trades, +0.197R, win 61.7% (break-even 51.5%), PF 1.52. Tuned p5d is not better. The live rule covers the Binance half only: 241 trades, +0.178R. "Bybit-only" is known only in hindsight |
| IDX, long only | Leaders Book: +14.7% a year, drawdown 16.0% on 2020-26, fails 1 of 7 items (v10 made 35.0% on the same dates and stocks, on its own tuning years). 2021 and 2025 carry it; with delisted stocks about 12% |
| Crypto intraday and limits | No edge above cost survives. Crowded Flush: design +2.52% a basket, unseen +0.44%, fails 3 of 6 items |

## Limit or market order
- At the bid for up to an hour, then at market: about 0.1% a trade better than a market order; 95-98% fill.
- One ATR away: the filled trades would have made -0.73% at market, the missed ones +4.99% (2024-26: -2.28% and +4.02%).
  A limit away from the market collects the losers. It does not create an edge.

## Win rates above 65% (Rassam's second ask, same day)
Rassam asked for win rates above 60%, preferably above 65%, that still make money, and for more green days.
| Strategy | Old data | Unseen data | Verdict |
|---|---|---|---|
| Funding carry: long spot, short perp, enter above 0.05% funding a day, 20 pairs | 2020-23: 70% of trades won, 69% green days, +20.6% a year, drawdown 1.0% | 2024-26: 48% won, 59% green days, +3.2% a year, -0.2% at 2x costs | FAILS 3 of 5 |
| Listing Decay Short, half off at 0.75R, stop to break-even | 68% and 69% | All coins 65.27% of 452, +0.142R; Binance 64.98% of 257, +0.145R | FAILS its 65% mark on Binance by one trade |
| The same at 0.5R | 75% and 75% | All coins 70.9% of 501, +0.087R; Binance 70.8% of 288, +0.091R | above 65% with a profit, at half the profit a trade; second look at these signals |
| The live exits (half off at 1R) | 63% and 63% | Binance 60.6% of 241, +0.178R | live |
| IDX calm breakout (A): new 250-day high, calm ATR, IHSG gate; stop 6 ATR, a third off at 2.5 ATR, then break-even | 2005-19: 75.3% (break-even 60.9%), +4.29% a trade | 2020-26: 69.2% of 1,028 (break-even 54.6%), +6.70%; account 17.6% a year, drawdown 26.1% | wins above 65% with a profit; FAILS its frozen rule on drawdown (limit 25%) |
| IDX market dip, calm leader (B): IHSG 2% under its 5-day high, top fifth by 12-month return over volatility; same exits | 74.8% (54.5%), +7.59% | 67.5% of 431 (52.4%), +7.30%; account 12.5% a year, drawdown 24.8% | PASSES all 6 items, narrowly, on 36 entry days |

- Carry pays when the crowd is greedy: 2024 won 68% of its trades, 2025 won 26%. Funding, not price, is the whole return.
- Every point of win rate on the listing short costs profit: +42.9R, +37.2R and +26.4R in total on Binance at 1R, 0.75R and 0.5R.
- Rassam kept the 1R exit on 2026-12-22 (D-212).
- **The two IDX rules win often but lose in weak years.** Without 2021 and 2025, A wins 65.2% and loses 1.36% a trade; B wins
  61.8% and loses 1.27%. Of A's 1,028 trades, 560 end at the break-even stop with a mean of +3.2%; the average loss is 25.2%.
- With delisted stocks included (exchange data from 2022-12) both are weaker: A 65.6% and +3.2%; B 63.2% and +1.4%, -0.2% at 2x costs.
- The exit makes the win rate: random stocks bought on A's days win 64.1% with the same exit, but earn +2.5% instead of +6.7%.
- v10 made 35.0% a year on the same years with 37.7% wins, about twice what A made.
- Neither IDX rule is on paper. A failed its unseen read, and `config/risk.yaml` keeps such rules off the paper route. B needs an
  independent review first. The market gate has been shut since 2026-03-02, so neither would have a trade now.
- The lead recounted both rules from the raw trade files: same counts, win rates, means and yearly table.

## Hedged pairs with many green days (Rassam's third ask: "find other ones" like funding carry)
| Rule | 2020-09 to 2023 | Unseen 2024-01 to 2026-11 | Verdict |
|---|---|---|---|
| **Crash-gap inventory:** 30 pairs long spot, short perp while funding is positive; sold when the perp falls 1.5% or more below spot | 70.4% green days, +15.2% a year, drawdown 0.59% | 66.2% green days, 84% green weeks, +5.6% a year, drawdown 0.51%, worst day -0.32%; 66.4% of 678 trades won; +1.4% a year at 2x costs | PASSES its 5 items; small |
| Hot-funding pair: opened above 0.30% a stamp, held up to 5 days | 86.9% won, +6.1% a year | 17 trades, 59.1% green days, +0.3% a year | FAILS: such funding almost vanished |
| Funding gap between Binance and Bybit perps, both sides hedged | 2021-23: 76% won, +5.9% a year | 44% of 81 won (break-even 30%), +2.7% a year, 55% green days, drawdown 6.1% | FAILS 5 of 6 |
| Funding gap between Binance and Hyperliquid perps | 2023-06 to 2025-02: 95% won, +12.1% a year | 2025-03 to 2026-11: 5 of 9 won, +0.3% a year | FAILS 5 of 6 |

- By year the inventory made +11.2% (2024), +2.1% (2025) and +3.2% (2026, 11 months). Funding is 81% of the gross gain.
- **Its result hangs on the fill in a crash.** Six minutes late: +4.4% a year. Worst price of the minute on both legs: -2.0% a year and
  a 7.3% drawdown. Forced closing of winning shorts, exchange outages and rejected orders are not modelled.
- Fast gap trades look like 80-95% winners on one-minute bars. Rebuilt from trade files with a 5 second delay they win 27-30% and
  lose about 1% a trade. That high win rate was the assumed fill, not an edge.
- The Hyperliquid gap closed: its median fell from 10.0 bps a day in 2023 to 1.3 in 2026, and a trade needs 14.75. The Bybit gap now
  comes from short squeezes that end before the fees are earned back; one coin rose 5.8x in a day against it.
- Quarterly futures against spot or perp, USDC and coin-margined perps: dead on design data (234 versions in that lab).
- About 2 green days for each red one is the best any book in this round reached. Nothing came near 10 to 1.
- The lead recounted the inventory from its hourly returns and trades: same figures; drawdown marked hourly 0.55%.

## Mistakes made and corrected
- The lead's shuffled-coin control for the Flow Book was broken (its fake books held about 5 names, not 71). The reviewer's
  random-score books peaked at Sharpe 1.08 after 2024, against 1.75 for the matching real book.
- A first December figure used 18 days of funding and was redone with the full history: -2.29% over December 1-20.

## Spent windows
Crypto cross-sectional daily flow and funding 2024-01 to 2026-11; market-flush rebounds 2024-01 to 2026-11; Listing Decay
Short on every coin 2024-07 to 2026-11; IDX ranked books 2020-01 to 2026-12.
