---
type: research
status: done
tags: [research, crypto, idx, us, round-18]
source: claude
updated: 2026-12-22
---
# Strategies round 18 (2026-12-22)

Rassam: "another round of improving all of the strategies, finding all the new strategies ... better grading and better
results", and, before the start, an average of at least 1R a trade and protection against sudden BTC dominance moves, news,
manipulation, stop hunts and liquidity sweeps. Decision: D-215. Files: `scripts/research/round18/` (`BRIEF.md`, `ASKS.md`,
`STATE.md`, one folder a lab, each with `report.md`).

## Answer
**No new strategy passes, and no change to an existing one does.** What improved is the truth of the grades: the backtest
bought IDX stocks locked at their limit, sold them on locked days, and every saved IDX grade used old costs. The two IDX rules
on paper earn less a trade than their reports said (v10 +0.51R, not +0.61R; Alt v4 +0.51R, not +0.67R).

## Labs
| Lab | Result |
|---|---|
| Portfolio of the passed rules | Fails its frozen test: beats the best single sleeve in 56% of paths (90% asked). The lower drawdown came mostly from the crash-gap inventory, which is close to cash |
| IDX core (v10, Alt v4, Calm v5) | 40 layers, two read on 2020-26, none passes. v10 unchanged 35.0% a year, best layers 25.2% and 28.8% |
| IDX new data | idx.id publishes a monthly profit table (from 2021-01) and daily summaries (from 2020-01). Book F2: 30.2% then 42.1% a year, fails one item (2026 is negative) |
| Crypto sudden events | Nothing passes; table below |
| Crypto new sleeves | Spot-flow blend: Sharpe 1.52 in design, -0.12 unseen. Trend on majors helps the Flow Book in design only |
| US, forex, commodities | Trend tilt on 17 ETFs: Sharpe 0.80 in design, 0.13 unseen. With FOMC days 0.91 and 0.08 |
| Forecast models | 80% bands hold 79.7% live. Next-hour direction 47%. No challenger promoted, no new model |
| Grading audit | Engine free of lookahead; nine faults, bug fixes applied |
| Web research | 14 ideas, none ready-made. A re-audit takes the CTREND factor from Sharpe 2.08 to 0.01 |

## Blind reviews
- **Crash-gap inventory (round 17):** holds. Rebuilt +6.07% a year on 2024-26, but Treasury bills made 4.48%, and in 2025-26 the
  book made 7.0% against 8.0% for bills. Not worth wiring now.
- **IDX profit book F2:** holds with changes, not proven. Rebuilt 39.9% a year unseen. From May 2022 without 2025 it makes 4.0% a
  year. Profit data adds -0.8 to +32.7 points a year over the year-high rank alone. Share counts are wrong in two monthly
  tables (2021-02, 2025-04). It failed a sealed read, so the paper route (D-188) keeps it out unless Rassam decides otherwise.

## Sudden events and the Crypto Flow Book (design 2020-09 to 2023, before costs)
Leaving the book and returning costs about 0.35%. The book normally earns +0.09% in 24 hours.

| Event | A year | What follows |
|---|---|---|
| BTC dominance jumps | 22 | Book -0.13% in 24h |
| CPI, jobs, Fed | 28 | Book -0.14% in 24h; stepping aside cuts Sharpe from 1.88 to 1.58 |
| Liquidation cascade | 16 | Book -0.11% in 24h |
| Sweeps of highs / lows | 46 / 91 | Book -0.20% in 72h after highs, nothing after lows |
| Sudden liquidity loss | 20 | Book -0.41% in 7 days; a guard built on it failed unseen (Sharpe 1.67 to 1.62) |
| A coin dumps 8%+ in an hour | 41 | Rebounds 4.6% in 24h, against a short |

**Stop hunts:** [[Crypto Listing Decay Short]] with its stop judged on the 4-hour close made +0.260R against +0.206R unseen. Sharpe rose
0.14 against a bar of 0.15 and drawdown went from 4.2% to 4.8%, so it is a near miss. The worst trade lost 3.78R.

## The 1R question
No rule reaches 1R a trade and passes the gates. v10 signals in the top tenth by residual momentum did average +1.09R in design and
+1.37R on 2020-26, on about 10 trades a year, and an account taking only those made 13.2% a year against 35.0% for all of them.

## The 5% open-risk limit
Counting risk from the current stop gave v10 35.6% a year against 19.5%. That is exposure: with the same money invested, the
first-stop count made 32.3%. Two lower-limit opens in a row would cost 42-51% of the account at worst, against 29-48%. Left as is.

## Grades
All 26 saved IDX batches were rerun on the same stocks and dates with one tick of slippage a side, today's rules and the bug fixes.
16 fell, 10 stayed, none rose. v10 keeps its A (+0.613R to +0.507R).

| Strategy | Old | New |
|---|---|---|
| 52-Week High Hold v10 (on paper) | A | A |
| 52-Week High Hold Alt v4 (on paper) | A | C: -0.004R without its best 9 stocks |
| 52-Week High Hold v8 (retired) | A | B |
| 52-Week High Hold v9, Alt v3 (retired) | A | C |
| Daily Gap-Down Reversal | B | D |
| Opening Range Break v3, Gap-Down Reversal v3 and v4, Near-High Squeeze | C | D |
| VWAP Reclaim v3, Prior-Day High Break (daily and hourly v3), Foreign Accumulation | C | F |
| RSI2 Snapback v3, Squeeze Release v3, ABCD Reversal v3 | D | F |

Sweep Reclaim v3 still shows D from an older batch marked out of date; its rerun is F. Crypto and US batches were not rerun.
v10 and Alt v4 were tuned on years inside these tests, so their letters flatter them.

**Fixed in `src/edgewise/backtest/`** (`audit/patches.diff`, tests in `tests/test_grading_audit.py`): no buys on a session locked at the
upper limit, no exits on one locked at the lower limit, one out-of-sample date for every stock, the 2x-cost gate reads
out-of-sample trades only, whole entry months are resampled as well as stocks, yearly figures use the bars a stock really
has, and a saved grade says when its costs or rules have moved.
**Not applied, Rassam's call:** `drawdown.diff` (drawdown of the paper account marked daily; lifts four letters) and
`mc_gate.diff` (adds the Monte Carlo limit already in `config/risk.yaml`; v8 would fall to C).

## Spent windows
US, forex and commodity ETF trend 2018-26; spot taker share, hourly skew and residual momentum as daily crypto ranks 2024-26;
IDX profit ranks 2025-26; a liquidity-loss guard on the Flow Book and a 4-hour-close stop on the listing short 2024-26.

## Not tested
Spoofing, unscheduled news, MSCI small-cap and FTSE changes, buybacks, UMA and suspension notices, forced closing by the exchange.

Related: [[2026-12-22 Strategies round 17]], [[Crypto research ledger]], [[IDX research ledger]]
