# Round 19, lab "autopsy": what the paper trades teach (2026-12-22)

**Verdict: no new strategy. Both long-history findings are DEAD.** The paper losses are explained, and most came from house rules, not bad luck.
Source: a copy of `paper.json` (308 closed trades, 286 unfilled orders). All crypto plans were replayed on 1-minute bars. The ledger is honest:
two fills or exits lie more than 15 bps outside the traded range, and the replay matches the ledger's R with correlation 0.93.

## Where the money went
| Crypto, USDT | | IDX, Rp | |
|---|---|---|---|
| Before fees and funding | +355 | Before fees | -5,414,100 |
| Fees | -4,628 | Fees | -382,431 |
| Funding | -453 | | |
| **Net** | **-4,726** | **Net** | **-5,796,531** |

- **IDX: all 25 closed trades were "near misses".** The strategy had not fired. In 24 of them the missing condition was market breadth or
  regime, the filter that makes these rules work. 18 were bought on one day (14 December) and lost Rp 3.4m. Near misses are off since D-206.
- **Crypto: the bot said "alts bear" and still bought.** 118 longs under that label lost 6,540. 109 shorts under it made 4,617.
  Without those longs the account is at +1,814. This is hindsight from one falling week.
- **The picks had no skill.** After 24 hours the longs were 0.2% better than the other coins in the ledger, the shorts 0.9% (t 0.4 and 1.6).

## The same trades done differently (intraday limit plans, average R)
| Version | Longs | Shorts | All |
|---|---|---|---|
| As planned, 2R target | -0.10 | +0.41 | +0.13 (t 1.2) |
| Reverse trade | -0.13 | -0.55 | -0.32 |
| Market order at once, missed orders included | -0.37 | +0.34 | 0.00 |
| Maker fees | -0.08 | +0.44 | +0.15 |
| 5R target | -0.30 | +1.41 | +0.45 |
| No stop or target, out after 72 hours | -6.90 | +4.99 | -1.63 |

Reversing did not help. 226 of 258 unfilled intraday orders ran to the target without filling, yet buying them at market came out at zero.
Everything that looked good was the market falling. The bad hours (04 to 08 UTC) and the good order-block shorts both vanish on 707,093 past plans.

## Finding 1 on history: trade only the side that is winning (2020 to Nov 2026)
Swing limit plans on the side the alt market moved made +0.08 to +0.11R a fill, but scoring recent winners adds nothing to plain index momentum.
As a real book of 40 or 100 slots, all 96 versions made money, with a median Sharpe of 0.5.

| Rolling, 1x, after costs | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | a year | Sharpe | worst fall |
|---|---|---|---|---|---|---|---|---|---|
| Ten best of earlier years | +50 | -2 | +14 | -13 | +5 | -8 | +6.1% | 0.37 | 39.5% |

**DEAD.** Most of the gain is 2021. Costs x2 was not run, because it already fails at normal cost.

## Finding 2 on history: a model learns which of the bot's trades to skip
Trained each year on earlier closed plans. Intraday, 2022 to 2026: all plans -0.10R, best half -0.05R, best tenth +0.02R (t 0.7). It learns to
avoid tight stops, where fees are largest, and nothing more. Swing: best tenth +0.13R (t 0.9). **DEAD.**

## Also tried
- **Hourly forecast.** Live it has been wrong more than right (right 43% to 51% of the time; alts 4h -24 bps a call, t -2.5, 15 days). As a trade over 2024 to 2026
  the best fade version is a standing alt short. Rolling Bitcoin choices lost 21% and 17%. DEAD.
- **A coin's own stop-outs or wins.** The next 7 days differ from other coins by 0.4% at most, under the cost of a hedged trade. DEAD.
- **Share of virtual trades stopped out, as a market signal.** Best Sharpe 0.61 of 23, and negative in each of 2024, 2025 and 2026. DEAD.
- **IDX leaders book, buy at the signal day's close.** Better in 12 of 12 versions, by about 1.1 points a year (t 2.4). It needs a fill in the
  16:05 session, which daily data cannot prove. Selling at the close looked worth 2.3 points until limit-down closes were blocked, then it cost 0.8.

## Faults, by cost
1. IDX near misses skipped the breadth filter (Rp 5.8m, all of the loss). New ones are off since today (D-206),
   but **all 20 IDX positions still open are the same kind**, each missing breadth or regime.
2. Nothing stops a pick against the bot's own market reading (6,540 USDT).
3. Paper accounts have no margin or open-risk check. On 30 November open trades used 282,057 of margin on a 100,000 account, 8.4x gross, with
   13.5% at risk against a 5% cap. `portfolio/risk.py` lists that cap under `NOT_CHECKED`. 26 of the 27 were hand orders.
4. No limit on trades from one signal: 44 ICT Sweep trades in one day (-4,934; 19 by the bot, 25 by hand), 18 IDX buys in one day.
5. Stops under 1% of price pay 0.14R in fees. On history those plans lose 0.22 to 0.51R a fill.
6. Limit fills are charged the taker fee. At 2 bps the account would be about 1,600 better, so the ledger is slightly harsh.
7. The options bot logged its first two chances (BTC and ETH, 18 December) as "late" and has never traded.
8. WIDI had no price data from 14 to 21 December and raised the same error daily.
9. Backtest data: IDX opens equal the close on 98% or more of liquid days in 2011-12 and about half in 2013-14. Any "buy at the open" result
   there is a buy at the close. This touches the early years of the idx52w lab.

## What could be wrong here
- The paper sample is mostly one week (30 November to 6 December), and its trades overlap.
- The stored plans use spot candles and fill on touch, which flatters resting orders.
- 1,237 versions are listed in `trials.csv`. About 210 of them have no number there, only the script that prints it.

Code: `flat.py`, `fetch1m.py`, `audit.py`, `variants.py`, `whatif.py`, `faults.py` (paper); `plans.py`, `sidevote.py`, `sidevote2.py`,
`dipbook.py`, `dipgrid.py`, `learner.py`, `coinevents.py`, `capit.py`, `fcast_trade.py`, `idx_exec2.py` to `idx_exec4.py` (history).
`returns_DEAD_dip_book.csv` is kept for the portfolio lab as a record, not as a candidate.
