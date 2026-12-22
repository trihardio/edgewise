# Round 17, intraday and limit-order lab (2026-12-22)

**Verdict: no intraday crypto edge above cost that survives the sealed years. Do not wire anything from here into the bot.** One rule looked strong in design and
failed its single sealed read. The limit-order question has a clear answer that held in both periods: a limit at the bid beats a market order by a little; a limit
placed away from the market throws the edge away.

## The gap between edge and cost (design 2020-07 to 2023-12, gross, top 100 coins unless noted)
| What | Gross move | Cost | Edge / cost |
|---|---|---|---|
| Laggards catching up with BTC, 1h (pair) | 0.05% | 0.47% | 0.11 |
| 4h reversal, next 1h (pair) | 0.03% | 0.24% | 0.13 |
| 24h taker flow, next 8h (pair) | 0.09% | 0.21% | 0.45 |
| Same-hour seasonality, 24h (pair) | 0.03-0.05% | 0.10-0.17% | 0.3 |
| BTC/ETH by hour or weekday, holds to 24h | 0.1-0.2% | 0.14% | about 1 |
| Forced selling, whole market, 24h, design | 2.82% | 0.30% | 9 |
| Same rule, sealed 2024-26 | 0.74% | 0.30% | 2.5, but not separable from luck |
Pair cost = 0.60% x the share of names replaced. Fast facts rank coins very reliably (t up to 29) and still pay a tenth of the cost.

## Route tree
| Route | Result | Why |
|---|---|---|
| R-D clock premium BTC/ETH | dead | 2 of 217 cells clear 0.28% in both halves, both 48h holds that carry market drift |
| R-E BTC lead to alts | dead | real, 0.05% against 0.47% |
| R-C same-hour seasonality | dead | 0.3x cost |
| R-B1 flush rebound hedged with BTC | dead | +0.90% net, but -0.13% at 2x cost in even quarters |
| R-B2 flush rebound, no hedge, crowded longs | passed design, FAILED sealed | below |
| Mirror: short market-wide spikes | dead | -2.99% a basket: spikes continue |
| R-A hourly long/short book | dead | with funding it is the lead's book again (daily correlation 0.74-0.79); fast flow has gross Sharpe 3.0-3.6 and is negative at 2x cost |
| R-G best hour for a daily book | weak | Sharpe 2.0-2.4 (odd) and 1.5-1.85 (even) across all 24 hours, odd/even rank correlation 0.24 |
| R-F market vs limit | answered | below |

## The frozen rule: Crowded Flush
The top 100 coins fall 3 sigma or more on average in one hour while funding is above its 30-day mean: buy the fifth that fell most (no memecoins), sell after 24h.
| | Design | Odd | Even | Sealed 2024-01 to 2026-11 |
|---|---|---|---|---|
| Baskets | 180 | | | 142 |
| Net a basket, 1x | +2.52% | +3.34% | +1.72% | +0.44% |
| Net, 2x cost | +2.22% | +3.05% | +1.42% | +0.14% |
| Win rate | 68% | | | 52% |
| Without the 10 best days | +1.29% | | | -0.31% |
| Gross vs random 95th percentile | 2.82 vs 1.53 | | | 0.74 vs 0.83 (91.8th percentile) |
| Max drawdown (1/3 equity a basket) | 22% | | | 20% |
| Coin trades: bid limit, 5 ATR stop | +2.19%, win 60.9% (break-even 43.2%) | | | -0.06%, win 49.3% (break-even 49.8%) |
| Demo account, 0.10% risk a coin | +8.7% a year, DD 5.5% | | | -0.9% a year, DD 12.3% |

Net by year: 2020 +3.14, 2021 +5.23, 2022 -0.26, 2023 +1.91, 2024 +1.18, 2025 -1.03, 2026 +1.20.
Pass rule: count, 2x cost and 2 of 3 years passed; random control, ex 10 best days and demo account failed. So it failed.
Why: 2021 carried the design mean. In sealed years flushes kept falling more often: two baskets on 2025-10-10 lost 22% and 16%. The 5 ATR stop made it worse (stopped 14% of
trades, basket +0.44% without it, -0.16% with it). The crowded gate, best in design, did not help (+0.61% net without it).

## Limit or market? (15m bars, filled only when price trades through by a tick, exit 24h after the signal; net % per signal)
| Entry | Flush, design | Flush, sealed | Random, design | Random, sealed |
|---|---|---|---|---|
| Market | 2.05 | 0.66 | -0.06 | 0.21 |
| Bid for 1h, then market | 2.15 | 0.73 | 0.03 | 0.30 |
| 0.5 ATR away, 8h | 1.75 | 0.47 | 0.09 | 0.06 |
| 1 ATR away, 8h | 1.28 | 0.37 | 0.13 | 0.11 |
| 2 ATR away, 8h | 0.45 | 0.41 | 0.10 | -0.01 |
- At the bid 95-98% fill within an hour. The gain is 0.07-0.10% a trade: maker fee instead of taker, and no entry slippage. It rests on the assumed 0.10% slippage.
- Away from the market the order picks losers. Flush, 1 ATR, design: the filled trades would have made -0.73% at market, the missed ones +4.99%. Sealed: -2.28% and +4.02%.
- No limit turns a signal without an edge into one: random entries stay between -0.06% and +0.13% in design for every order that waits up to 8h.

## Use it
- Stop placing limit plans away from the market for any signal that is supposed to have an edge. Rest at the bid for up to an hour, then take the market.
- Tight stops and early targets sell a rebound: in design a 2 ATR stop cut the basket from 2.35% to 1.47%, a 5% target (15% stop) to 1.05%.
- For the lead: 7-day residual momentum is independent of flow + funding (correlation 0.28), but alone it nets Sharpe 1.02, 0.44 at 2x cost, and lost in 2023.

## Versions and checks
745 cells and rules (`versions.csv`), 69 of them in the flush family. Deflated Sharpe in design 0.69 (family), 0.38 (790 counted in FREEZE.md; the recount is lower).
No lookahead: 20 of 20 signals identical on data cut at the decision bar. Sealed bars were built only after FREEZE.md existed and read once.

## Not tested, and weak points
- R-B2 was opened after R-B1's table had shown the unhedged version ahead, so its design numbers are flattered. The sealed read is the fair one.
- Slippage in a flush is assumed at 0.10%; no order-book data. Real cost in those minutes is probably higher.
- The memecoin list is today's CoinGecko category, not point in time.
- No 1m or 5m bars, open interest or liquidation feed; queue position at the bid is not modelled beyond the trade-through rule.
- The flow signal's entry table was run on design only, to keep the lead's sealed years unread. Sealed 2024-26 is now spent for market-flush rebounds.

## Files
`ROUTES.md` `FREEZE.md` `versions.csv` · `build.py` `hx.py` `map.py` `clock.py` `events.py` `flush.py` `flush2.py` `flush3.py` `exec15.py` `exits.py` `booka.py` `size.py` `final.py` · results in `out/`
