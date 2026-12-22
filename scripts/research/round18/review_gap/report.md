# Independent review: crash-gap pair rule (round 17, rule A)

**Verdict: HOLDS WITH CHANGES.** I rebuilt the result and could not break it: +6.1% a year in 2024-26 against their +5.6%. The changes are about what it is worth.
1. It is a funding trade that made its money in early 2024. In 2025 and 2026 together it made 7.0%; Treasury bills made 8.0%.
2. All of its lead over bills came in one quarter: 2024 Q1 gave +4.7 points of a +4.3 total.
3. The crash exit adds about 1 point a year if it fills within a minute, and nothing if it fills 5 minutes late.

Worth a small paper test of the fills. Not worth real money at the funding of 2025-26.

## My numbers (own ledger, `bt.py`; $100,000; hourly marks; costs 0.10% + 0.05% + slippage a side)
| | a year | drawdown | 2024 | 2025 | 2026 (11 mo) |
|---|---|---|---|---|---|
| 1x cost | +6.07% | 0.39% | +11.0 | +3.1 | +3.8 |
| 2x cost | +1.85% | 1.35% | +5.9 | -0.7 | +0.3 |
| no crash exit | +5.97% | 0.31% | +10.3 | +5.0 | +2.2 |
| no crash exit, without one freak trade | +4.93% | 0.31% | +10.3 | +1.8 | +2.4 |
| bills (FRED DTB3) | +4.48% | | +5.25 | +4.26 | +3.57 |

- Split at 1x, points a year: funding +7.73, price gap +2.81, costs -4.62. Green days 70%.
- Freak trade: BROCCOLI714, 2025-12-31, made $3,594 on a $2,803 pair in the no-crash book. It hides the value of the crash exit in the raw comparison.
- Design 2020-09 to 2023-12: +16.07%, drawdown 1.23%; 2x cost +9.33%; no crash exit +11.99%, drawdown 3.73%. Years: +4.0 (4 mo), +38.0, +3.7, +10.4.
- One design trade (ASTR, 2023-12-18) made $3,721 of gap on a $3,904 pair.

## Attacks (a year, sealed, against +6.07%)
| Attack | Result |
|---|---|
| Signals 1 / 8 / 24 hours older | +5.98 / +5.77 / +6.20: no lookahead in the averages |
| Price and funding bars after a date wiped (volume and one-minute data not wiped) | the past does not change (`test_ledger.py`) |
| Crash exits at real trades (226 of 226), 2 / 10 / 60 seconds late | +6.60 / +6.38 / +6.13 |
| Same, 5 minutes late | +4.51, drawdown 3.00% |
| Minute bars: 1 / 5 / 15 minutes late | +5.27 / +4.67 / +4.62 |
| Worst price of the minute on both legs | -3.10, drawdown 9.98% (both extremes at once; not a real fill) |
| Spot sold on time, perp 5 minutes late | +2.90, drawdown 1.88% |
| Perp closed first (as in auto-deleveraging), spot 5 minutes late | +7.85, drawdown 0.96%: helped by where prices went, not a safe plan |
| Crash exits fail on 10-11 Oct 2025 | +6.08 |
| Without the 10 best days / 5 best coins | +5.22 / +5.62 |
| $20M+ a day on both legs | +4.21; 2026 -0.4; 27 pairs |
| 20 bp slippage where spot trades under $5M a day | +4.22 |
| Account $10,000 / $100,000 with today's perp step sizes | +6.06 / +6.07 |
| Random 20% of coins removed, 12 draws | +5.60 to +6.27; crash exit better in 10 of 12 |

- **Fill model:** the minute mean overstates the gap sold by 0.50 points (standard error 0.18). The rule takes back 0.35 + 0.20, so it is about right.
- **Slippage:** live books on 2026-12-22 cost 14.1 bp a pair at $250 a leg and 26.6 bp at $2,500, against 20 assumed. That gives +6.80% at $10,000 and +5.26% at $100,000. One quiet snapshot, not a crash.
- **Funding:** 4,284 stamps match the archive, none missing. Intervals of 1, 2, 4 and 8 hours are all in the data; daily sums handle the changes.
- **Prices:** 432 hourly bars downloaded again, 0 differ.
- **Coin list:** 100 of 445 perps and 94 spot pairs are dead today, so dead coins are in. About a dozen coins with a spot pair (S, W, G, D, JUP, SYRUP and others) are missing because no spot file was cached. Not tested.
- **Delisted legs:** 13 pairs closed at the last joint price, together +$169. The cost of a forced exit after a delisting notice is not modelled.
- **Missed crash minutes:** their one-minute files skip days when a held coin was too thin. I fetched those days: crash exits go from 60 to 78 a year and the return from +5.85 to +6.07.
- **Margin:** with every coin at its hour high together, futures-wallet equity never fell below 19.9% of the short value (14.8% in design). No liquidation at cross margin with all idle cash in that wallet. On isolated margin this does not hold.
- **Idle cash:** 38% of the account on average. At bill interest the book makes +7.86% (2025 +4.91, 2026 +5.17). Bills are not available inside a futures wallet, so treat this as a ceiling.

## Against their report (opened after the numbers above, except the BROCCOLI714 and live-book slippage runs)
| | theirs | mine |
|---|---|---|
| 1x / 2x cost | +5.6 / +1.4 | +6.07 / +1.85 |
| 2024 / 2025 / 2026 | +11.2 / +2.1 / +3.2 | +11.0 / +3.1 / +3.8 |
| No crash exit | +4.9 | +5.97 (+4.93 without the freak trade) |
| Drawdown | 0.51% | 0.39% |
| Design | +15.2, no crash exit drawdown 0.88% | +16.07, no crash exit drawdown 3.73% |
| Worst price of the minute | -2.0 | -3.10 |

- Same picture. About half of my extra return is the added one-minute days; I did not trace the rest. My window ends 2026-11-30, theirs 2026-11-27.
- I did not trace the design drawdown gap (3.73% against 0.88%). Mine falls from 2021-05-19 to 2021-05-27.
- Their report says it was not compared with dollar interest. That comparison is the main change to the conclusion.
- Their frozen pass test still passes on my numbers, but "more than without the crash exit" passes by only 0.10 points before the freak trade is removed.

## Paper version: what it must record
1. Each crash: signal time, order times, both fills with size, the best bid and ask and depth at that moment, and the gap 2, 10, 60 and 300 seconds later.
2. Rejects, time-outs, seconds with one leg open, and any auto-deleveraging or outage notice from Binance.
3. Funding received against the published rate; real fee tier; spread paid on ordinary opens and closes.
4. Futures-wallet equity over short value each hour; delisting notices and the exit price.
5. The same book without the crash exit, and bills, side by side.

## Smallest faithful live design
- One websocket for best bid and ask on both legs of the held pairs (30 at most). Test the gap at each closed minute. One REST pass an hour for funding, volume and entries.
- Crash exit: send both legs together at market. If one leg fails, retry for 10 seconds, then close the other leg. Never leave one leg open past 60 seconds.
- Ordinary opens: spot first, then the perp for the filled quantity. If the perp fails, sell the spot.
- Cross margin, idle cash in the futures wallet, alarm at 15% equity over short value.
- Stop the test if the median real gap sold is under 1.0% after 30 crash exits. My proposal, not tested. At 60 to 80 crash exits a year, 30 take about 5 months.
- Untested idea: hold pairs only while 7-day funding after costs beats bills. It needs its own design test first.

## Not tested
Auto-deleveraging with real records, outages, order rejects, spot step sizes, tax, exchange default. Real-trade fills were rebuilt for 2024-26 only.
