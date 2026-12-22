# Intraday and limit-order lab: route tree (written 2026-12-22 before any result was seen)

Slices: design = entries before 2024-01-01 (choose odd calendar quarters, check even). Sealed = 2024-01-01 on, read once.
Cost unit: a taker round trip = 0.14% BTC/ETH, 0.30% other coins; a long/short pair = twice that.
General kill rule (all routes): gross mean edge in the choose quarters under 2x its cost, or the sign flips in the check
quarters, or a matched random control does as well: route dead, no further variation.

| Route | Who loses to us | First test | Kill rule |
|---|---|---|---|
| R-A Hedged cross-sectional book on hourly/4-hourly facts, slow turnover | Traders who pay up for size in a hurry; crowded longs paying funding | Edge map: spread of top vs bottom fifth, divided by the cost of the names that change | No fact with spread >= 2x cost-of-turnover in odd AND even quarters at top 100 or top 40; or it is only the lead's daily flow+funding book again (daily P&L correlation > 0.6) |
| R-B Forced-selling rebound, hedged with BTC | Liquidated longs | Events: 1h drop of k sigma with taker selling, forward residual return 1-72h | Mean residual rebound < 2x cost (0.44% with the BTC leg) in either half, or gone without the 10 best days, or no better than the same drop without taker selling |
| R-C Same-hour seasonality across coins (each coin's own return in the same hour on past days) | Scheduled flows (TWAP, daily rebalances) | Edge map | as R-A |
| R-D Clock premium in BTC/ETH (hour, weekday, weekend), one trade a day | Funds that must trade at fixed times | Mean return by hour and by weekday, odd vs even quarters | No window >= 0.28% a trade in both halves (2x of 0.14%) |
| R-E BTC lead to alts / laggard catch-up at 1-8h | Slow capital | Edge map (beta x BTC move minus own move) | as R-A. Round 15 found gross 0.15-0.26% per trade against 0.30%: one look only |
| R-F Execution study: market vs limit at the bid (1/4/8h) vs limit k x ATR away, 15m bars, trade-through fills | - (measurement, not a bet) | Run on signals that have a mean edge plus a no-edge random control | None: always reported |
| R-G Entry hour for a daily hedged book | Fee and spread payer at 00:00 UTC | Same daily weights traded at each of 24 hours | Best hour in odd quarters not in the top third in even quarters |

## Log
- R-D DEAD (clock.py, 217 cells): 2 cells clear 0.28% raw in both halves, both 48h holds that carry the market drift. BTC/ETH clock moves are 0.1-0.2%, one taker round trip. Back to the fork, next R-B.
- R-E DEAD (map, lag1/4/24): laggards do catch up (t 28) but by 0.05% at 1h and 0.06% at 4h against 0.46% cost.
- R-C DEAD (map, same_hr7/20): 0.03-0.05% a day at top 100, 0.3x cost.
- R-B ALIVE, but not in the form first imagined. One coin falling alone with taker selling rebounds little and depends on 2021. When the WHOLE
  market falls >= 3 sigma in one hour, the fifth that fell most rebounds +1.37% over BTC in 24h (253 days, t 5.3, odd +1.76, even +1.04, every
  year positive, +0.76 without the 10 best days). Next: R-B1, book with costs, one setting varied at a time around that centre.
  Kill rule R-B1: net mean per basket <= 0 at 2x cost in either half, or random entries matched on coin and month do as well.
- R-B1 DEAD (flush_v1.csv, 15 versions): hedged centre nets +0.90% a basket, but at 2x cost the even half is -0.13%. The BTC leg costs 0.18% and gives away
  BTC's own rebound. Step back to the fork "hedged or not".
- R-B2 (written before running): same signal, NO hedge, K = 3, 4, 5, hold 24h. Two gates with a reason, each tested once: longs were crowded (mean
  72h funding of the universe above its 30-day mean) and heavy market-wide taker selling. Kill: mean net below the 95th percentile of random entries matched
  on coins and month, or net at 2x cost <= 0 in either half, or net <= 0 without the 10 best days.
- R-B2 PASSES in design (flush_v2.csv, 12 versions): K3 + crowded longs, 180 baskets, net +2.52%, win 68%, 2x cost odd +3.05 / even +1.42, ex 10 best days +1.29,
  above all 300 matched random sets. "Heavy selling" gate adds nothing. Next: plateau check around it, and the mirror (market spike with crowded shorts, short the
  fifth that rose most), one look, kill as R-B2.
- R-B2 plateau (flush_v3.csv, 19 long versions + 2 mirror): every long version net positive, 18 of 19 positive at 2x cost in both halves (H4 even -0.08).
- MIRROR SHORT DEAD: -2.99% a basket. Market-wide up-spikes continue, they do not revert.
- R-F: three signals (flush long; slow-flow daily book long/short, top 40; random hours, same coins and months as the flush). 15m bars.
- R-F DONE (exec.csv): a limit AT THE BID is the best entry in all three signals (fills 96-98% in 1h, saves 0.10-0.13% a trade). A limit AWAY from the market loses
  per signal the further it sits when the signal has an edge (flush: market 2.05, bid 2.15, 0.5 ATR 1.75, 1 ATR 1.28, 2 ATR 0.45): the filled ones would have lost
  at market, the unfilled ones made +4% to +6%. On random entries no limit makes more than +0.13% inside 8h.
- Exits (exits.py, 12 versions): time exit 2.35% a basket; 5 ATR stop 2.18% (9% stopped); 2 ATR 1.47%; 15% stop with 5% target 1.05%. Tight stops and early targets sell the rebound.
- R-A DEAD (booka.py, 13 books): flow+momentum+funding on hourly tranches reaches Sharpe 1.77 but is the lead's book (daily correlation 0.79). Fast flow alone:
  gross Sharpe 3.0-3.6, all of it eaten (72h version -0.09 at 2x cost). 7-day residual momentum alone is independent (corr 0.28) but Sharpe 1.02, 0.44 at 2x, negative in 2023.
- R-G WEAK (hour.csv): 17:00 UTC best in odd (2.42) and top third in even (1.85), but the range over 24 hours is 2.01-2.42 odd, 1.50-1.85 even, rank corr 0.24. Not an edge.
- Design survivor frozen (FREEZE.md), sealed window read once: FAILED tests 3, 4 and 6. Gross 2.82% a basket in design, 0.74% in 2024-26, 91.8th percentile of random.
  R-B is dead and the window is spent for the market-flush family. The crowded gate did not help out of sample (0.44% net with it, 0.61% without).
