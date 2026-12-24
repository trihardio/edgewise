# Round 21, one_account lab (2026-12-24)

## Verdict
**One shared account earns about 1% a year more on the coin books, and almost nothing more on IDX or US. It is a tidy-up, not a new source of profit.**

| Market | Books compared | Cost now, % of the money a year | Netting saves | Before and after |
|---|---|---|---|---|
| Coins (perps), 2022-26 | 11 | 6.3% with memecoins at 1% slippage (4.0% as the books were tested) | **+1.0%** (+0.7%) | 22.1% to 23.4%, Sharpe 2.90 to 3.05 |
| IDX, 2019-26 | 9 | 7.8% (5.6% is the tick) | +0.18% | 39.6% to 39.8%, Sharpe 2.35 to 2.36 |
| US, 2018-26 | 5 that can own the same thing | 4.0% | +0.03% | 26.57% to 26.60% |

The levels (22%, 40%, 27%) are the tested returns of books already chosen for being good. Do not plan on them. Only the differences are this lab's finding.

## Coins, by year (gain in points of the account)
| | 2022 | 2023 | 2024 | 2025 | 2026 | a year |
|---|---|---|---|---|---|---|
| Netting only, memecoins at 1% (the claim) | +0.9 | +0.8 | +0.9 | +1.5 | +0.9 | **+1.0** |
| Netting only, the books' own costs | +0.8 | +0.7 | +0.6 | +0.7 | +0.5 | +0.7 |
| Netting, daily books on resting orders for 4 hours | +1.6 | +1.8 | +1.2 | +1.5 | +1.1 | +1.4 |
| The same, fills only when price goes 4 times deeper through the order | -0.5 | -0.1 | +0.2 | -0.2 | -0.5 | -0.2 |
| Netting, no-trade band of 0.02% of the account | +0.9 | +1.0 | +1.0 | +0.7 | +1.1 | +0.9 |
| Netting, daily books traded every 3 days | +1.6 | +0.7 | +0.4 | +0.4 | -0.9 | +0.5 |
| Netting, daily books at 08:00 UTC instead of 00:00 | +2.0 | +0.9 | +0.7 | +0.7 | +0.1 | +0.9 |

(All rows but the first use the books' own costs, 0.15% a side on every small coin.)
- **Netting needs no setting and no forecast.** It earned something on every one of 1,795 days. About a third less margin is used (gross 0.81 to 0.53).
- **Resting orders:** 0.8 points a year on top, but the gain is gone under the harder fill rule. Test it on paper; do not count it.
- **Band, hour, slower trading:** small and unstable. Bands of 0.1% and more lose money, because one coin is only 0.1 to 0.3% of a shared account.
- **Everything made to wait loses 1 to 7% a year.** Stops, listing shorts and news trades must go at once; only the daily books may wait.
- **Choosing the way of trading each January from earlier years:** +1.04 a year over separate accounts (+1.7, +0.9, +1.5, +0.1 for 2023-26), of which netting is 0.64. With equal-risk weights it is +0.27 (t 0.6), worse than plain netting at 0.65. So choose nothing: net, and trade at 00:00.
- Best pairs to net: Winner Picker with ML Book (14% of their joint cost cancels), ML Book with Miner All (12%). Flow Book v2 and Flow Machine trade the same way, so little cancels.
- Coin Rotation moved to perps as a 12th book: 0.07%. Leave it on spot.

## Which books are not worth their cost?
**None fails on cost.** Each of the 11 coin books still adds to the account after its cost, also with half its edge gone.

| Book | Adds, % of the account a year | Cost it adds | Sharpe of the account with it, minus without |
|---|---|---|---|
| Flow Book v2 | 3.7 | 0.36 | +0.07 |
| Big Money Lean | 3.7 | 0.32 | +0.17 |
| Listing Short 2 | 3.1 | 0.18 | +0.13 |
| Flow Machine | 2.9 | 0.43 | **-0.10** |
| Team & Fund Exit | 2.7 | 0.16 | +0.08 |
| Winner Picker | 2.3 | 0.21 | +0.26 |
| Miner All | 2.2 | 0.57 | **-0.03** |
| ML Book | 1.8 | 0.20 | +0.13 |
| Failed-bounce Short | 1.7 | 0.27 | **-0.08** |
| New-venue Fade | 1.0 | 0.18 | +0.12 |
| Unlock Jump Short | 0.8 | 0.06 | 0.00 |

- Flow Machine, Failed-bounce Short and Miner All add return but no quality: they repeat the others. **Miner All is the most expensive** (8.2% of its own money a year, 12.0% with memecoins at 1%).
- A rule that dropped such books each January, from earlier years only, did worse than keeping all (Sharpe 3.40 against 3.56). So this is no proof that dropping them helps.
- IDX: every book pays its cost. Trend State, Rescue Pool and Quarter Opener change the Sharpe of the rest by 0.02 or less. Neural Three (14.9%) and Neural Rank (11.2%) cost the most.

## IDX: why netting does nothing
All nine books only buy, and mostly the same stocks: 80% of the money is in stocks two or more books own. Only 2.4% of the trading is one book selling what another buys that morning.
- Resting orders one tick better than the open: **-2.2% a year**, Sharpe 2.35 to 2.18. They fill on the losers.
- Bands, half-size days, holding sales back 1 to 5 days: more return in some rows, lower Sharpe in all.
- Refusing stocks where a tick is over 0.4 to 1.1% of the price: no better than refusing at random by a useful amount.
- One account of Rp 100m in whole lots works as well as nine (39.9%). Biggest single stock: 10% of the account on a normal day, 19% at most.

## Checks on the coin account
| | |
|---|---|
| Return 1x, 2022-26 | 23.4% a year, Sharpe 3.05, worst fall 3.8% (+12.9, +16.8, +22.0, +37.8, +26.8) |
| All costs doubled | 17.0%, against 14.7% separate |
| Without 2025 | 19.9% |
| Random direction, same trading, 300 runs | Sharpe -0.71 on average, best 0.45 |
| Bitcoin at the same swings | 1.3% a year |
| Random hour for each daily trade | gain +0.35 on average, best +0.64, at the books' own costs; 00:00 gives +0.67 |
| Leverage | 2x: 51% a year, worst fall 7.4%. 3x: 85%, 10.9%. With half the edge gone 2x makes 21% |
| Same bet as | Flow Machine 0.75, Flow Book v2 0.74: it is those books and nine others, not a new bet |

## What could break it
- The books were picked by rounds 19 and 20 on these same years. Drawdowns here are daily closes; 10 October 2025 was far worse inside the day.
- One account means one exchange, one margin pool, and one bug that hits all books. Each book still needs its own record inside, or nobody can tell which one earns.
- 13 other coin books (options, HLP vault, spot rotation, carry, cascade, fan tokens and others) were not netted. Their trades meet no opposite trade here, or are too few.
- The trades of the event books (listings, venues, posts, bounces) are placed at the right 4-hour step, not the exact minute. The five daily books alone save 0.83 of their 5.07, so the result does not hang on them.
- Watched Winners' coin part, Filing Drift, Insider Scorecard, Lock-up Fade and the Taiwan books were not rebuilt. They share few or no instruments with the rest.

## Tier
**WIN as a change to existing books, small:** +1.0% a year, positive in all five years, larger when costs are larger. No new signal.

Live source: none new. The 11 books already work out their targets every day from Binance's free data; one step has to add them up.

## Files
`engine.py` (shared account and its self-checks), `x1` to `x6` (trade lists; x0 and x4 prices and fills), `c1`, `c2`, `c3`, `d3`, `d4_meme.py` (coins; d4 writes the return files, run it last), `i1` to `i3` (IDX), `u1_net.py` (US), `trials.csv` (112 versions).
