---
type: research
status: draft
market: crypto
tags: [research, crypto, strategies, backtest, btc-filter, liquidation, trend]
source: claude
updated: 2026-11-28
---
# Crypto strategy lab (2026-11-28)

Rassam asked (while asleep, so every choice took the recommended option): "create, refine, and overall improve all of
the crypto strategies, and make new ones and get them C rank or better ... remember you can go long or short." Target:
at least 3 intraday and 3 swing crypto strategies at grade C or better on honest pooled tests. Result: **4 swing
strategies at C or better (3 graded A, 1 C), all one long-trend bet; 0 intraday at C** (best D). Nothing here is
called profitable: the gates passed are a ranking under the stated limits, not proof.

## Test setup
- Universe: `binance_top`, today's 40 most traded Binance USDT pairs that also have a coin perpetual
  (`data/crypto_universe.py`). 38 coins test in swing mode (HYPE and GRAM have under 200 daily bars), 40 in intraday.
  **Survivorship:** the list is picked today, so coins that died are missing and coins that rallied (ZEC) are in; it
  leans optimistic for longs and pessimistic for shorts.
- Bars: Binance spot (the perps are tested on their spot pair), `--end 2026-11-27`. Swing: daily bars from
  2018-01-01. Intraday: the batch keeps about 720 days for every market, so 15m, 1h and 4h bars run from 2024-12-08.
- Split: the batch's own, the first 70% of each coin's bars in-sample (IS) and the last 30% out-of-sample (OOS). For the
  old coins the swing OOS is 2024-03-30 to 2026-11; the intraday OOS is about 2026-06 to 2026-11. New coins' IS reaches
  into 2025-2026, so market-wide moves of those years are partly visible in-sample through them.
- Costs (batch): spot taker 0.1% a side, slippage 2 bps BTC/ETH and 10 bps others, funding 0.01% of notional per 8h on
  longs and shorts. A round trip on an alt costs about 0.4%; at 2x costs 0.8%.
- Demo account: $10,000, 1% risk a trade, 20% max position, 5% max open risk, crypto bucket 45%, no leverage.
- Discipline: every design step ran in a scratch harness that replicates `batch.run_one` but keeps only IS trades
  (`scratchpad/lab-crypto/lab.py`; it never prints OOS). The batch command is the only OOS look. All strategies need 3
  confluences to enter (min_score 3).

## New DSL function: `btc(expr)`
BTC is the crypto market factor, and the DSL could not read another symbol. `btc(expr)` (end of `build_functions` in
`src/edgewise/strategies/expr.py`, doc in `docs/strategy-dsl.md`) evaluates `expr` on Binance BTCUSDT bars of the same
bar size and reads it at each bar's close from the BTC bar stamped at or before it. Tests: `tests/test_btc_context.py`
(a value at bar t does not change when BTC bars after t are removed; a missing BTC bar reads the one before, never the
one after; BTC reads itself) and two calls added to the causality list in `tests/test_strategy_engine.py`.

## Official results (pooled batches, real repo, graded by `edgewise grades`)

| File | Kind | TF | Sides | Grade | OOS trades | OOS exp R | PF | Max DD (1% path) | Demo return | Avg win | Job |
|---|---|---|---|---|---|---|---|---|---|---|---|
| crypto-trend-donchian-v2.yaml | swing | 1d | long | A (88.7) | 160 | +0.99 | 3.08 | -16.3% | +47.8% | +56.9% | 4a4fd1998e14 |
| crypto-trend-pullback.yaml | swing | 1d | long | A (84.9) | 152 | +0.74 | 2.71 | -20.4% | +67.4% | +60.0% | c494bdadf7d1 |
| crypto-trend-donchian.yaml (v1) | swing | 1d | long | A (84.4) | 228 | +0.66 | 2.35 | -18.9% | +41.3% | +52.2% | c4b5a26c57ea |
| crypto-squeeze-breakout.yaml | swing | 1d | long | C (86.9) | 94 | +1.20 | 3.81 | -14.3% | +77.6% | +48.8% | e3180554c0c6 |
| crypto-crash-rebound.yaml | swing | 1d | long | D (45.0) | 39 | +0.12 | 1.34 | -6.2% | -3.2% | +14.0% | bc100ac2f1e2 |
| crypto-capitulation-reversal.yaml (v1) | intraday | 4h | long | D (67.7) | 26 | +0.37 | 2.00 | -5.4% | +7.8% | +5.9% | 99b414f19693 |
| crypto-capitulation-reversal-v2.yaml | intraday | 4h | long | D (67.5) | 32 | +0.14 | 3.85 | -0.8% | +2.3% | +4.1% | 8f3bccc0110c |
| crypto-flush-reclaim.yaml | intraday | 1h | long+short | F (35.7) | 56 | -0.17 | 0.55 | -11.8% | -9.0% | +4.7% | 5827de9f848d |

In-sample for the same jobs (pooled): Donchian v2 401 trades +0.94R; Pullback 387 +0.75R; Donchian v1 505 +0.84R;
Squeeze 307 +0.99R; Crash Rebound 184 +0.26R; Capitulation v1 119 +0.05R; Capitulation v2 279 +0.24R; Flush Reclaim
188 +0.28R. 2x costs (OOS gate value): Donchian v2 +0.87R, Pullback +0.66R, v1 +0.70R, Squeeze +0.95R.

## OOS look log (8 looks, each strategy at most 1 so far)
| # | Strategy | Version | What changed before the look | OOS result |
|---|---|---|---|---|
| 1 | Crypto Trend Donchian v2 | v2 | BTC 200d filter, 3-of-5 confluences, long only | 160 tr, +0.99R, 6/6 |
| 2 | Crypto Squeeze Breakout | v1 | new | 94 tr, +1.20R, 5/6 (trades) |
| 3 | Crypto Crash Rebound | v1 | new | 39 tr, +0.12R, 3/6 |
| 4 | Crypto Capitulation Reversal v2 | v2 | market-flush rule, 3.5 ATR stop | 32 tr, +0.14R, 4/6 |
| 5 | Crypto Flush Reclaim | v1 | new | 56 tr, -0.17R, 2/6 |
| 6 | Crypto Trend Pullback | v1 | new | 152 tr, +0.74R, 6/6 |
| 7 | Crypto Trend Donchian | v1 | none (pooled baseline for the v2 comparison) | 228 tr, +0.66R, 6/6 |
| 8 | Crypto Capitulation Reversal | v1 | none (pooled baseline for the v2 comparison) | 26 tr, +0.37R, 5/6 |

No parameter was changed after an OOS look. After look 4, two IS-only runs checked whether looser flush thresholds
could add trades (they could, but IS expectancy fell to +0.05/+0.06R); not adopted, no second look.

## What the grades do not say
- **A few trades carry the trend family.** Donchian v2 without its best 5 OOS trades: +0.13R (ZEC from 2025-09-08
  +45.5R / +830%, XLM, XRP, HBAR in Nov 2024). Without the coins ZEC, XLM, XRP and HBAR: Donchian v2 +0.17R PF 1.35,
  Pullback +0.25R PF 1.56, Squeeze +0.43R PF 1.98, v1 +0.09R PF 1.17. Those coins are on the list because they rallied.
  The grade's coin-clustered bootstrap passed (p05 above 0), but this is still the biggest risk to the result.
- **One bet, not four.** In-sample, 90% of Pullback trades and 66% of Squeeze trades sit inside a Donchian v2 trade on
  the same coin. All four are long-only BTC-bull-market trend trades; they fail together in a bear market.
- **By OOS year** (Donchian v2): 2024 37 trades +2.71R, 2025 67 trades +0.40R, 2026 56 trades +0.56R. The edge is
  positive every year but most of it came in the Nov 2024 alt run.
- Spot bars for perps; flat funding (real funding swings and often pays shorts); no leverage; the demo account skips
  trades with no room (Donchian v2 skipped 83 of 158), so its return is lower than the R figures suggest.
- Several variants were tried (55 IS runs below, 8 OOS looks): a grade is a ranking among what was tried, not proof.
  Next step for the A/C strategies is a forward test (paper), not money.

## What failed and why (in-sample, so no OOS look was spent)
- **Every frequent intraday idea lost after costs.** 1h/4h breakouts (momentum 4h, prior-day-high break with HTF
  trend, relative-strength momentum, daily-trend 4h entries), ICT/SMC on 15m and 1h (Silver Bullet -0.30R pooled IS,
  Sweep CISD POI v2 -0.09R, SR Flip -0.06R), range reversion (-0.16R), squeeze 1h (-0.04R). With a 0.4% round trip and
  1h stops of 1-2%, costs are 0.2-0.4R a trade.
- **Shorts lost on every horizon tried:** Donchian short mirror (-0.08R), daily bear-rally short (-0.07R), 4h rally fade
  (0.00R, +0.02R), pump fades on 4h and 1h (-0.03R, -0.06R, -0.07R), market-pump fade 4h (-0.16R). The average move
  after a pump is down (24h after a +15% day: -2.6% a day on average, 66% of days down), but stops above the pump get
  hit by squeezes, and the coin list itself is biased against shorts. (Another session's separate pump study reached the
  same conclusion out of sample: `strategies/crypto-pump-fade.yaml` is theirs, not part of this lab.)
- Daily RSI-2 dips in an uptrend: +0.03R. 4h pullback in trend: +0.04R. Elliott wave 3 with the BTC filter: +0.13R
  (below the gate). Harmonic PRZ: -0.17R. Breakout retest discount v2: -0.15R. 15m liquidation wick: +0.13R, 2x costs
  +0.08R.
- **The one in-sample intraday edge is event-driven:** market-wide flush rebounds. 4h: after a coin's 24h drop beyond
  -15%, +4.0% over the next 24h on average; a coin down 8%+ in 24h with BTC down 4%+ and RVOL > 2: +4.4%. 1h: coin 24h < -12%
  with BTC 6h < -2%: +5.2% over 24h, 66% of days positive. It needs flushes, and the June-November 2026 OOS months had
  few (26-56 trades over 40 coins), so no intraday strategy got enough trades to grade above D.
- Hour-of-day effects on 1h are about 0.1% or less over the next 1-4 hours (no edge after costs); the first hours of a UTC day do not predict the rest
  (correlation -0.03 to -0.06); alts that lag a BTC move do not catch up; "leaders on BTC up-hours" was +1.5% per trade
  but -0.04% without its best 5 days.

## Next
1. Forward-test (paper) Donchian v2 and Squeeze Breakout as one sized bet; Pullback as an add-on to the same trends.
2. Intraday: the flush-rebound edge needs more history than the batch's 720 days. Binance has 1h/4h bars back to 2017; a
   batch option to use them for crypto would give the event strategies enough OOS trades to judge (code change for the
   batch owner, not done here).
3. Shorts need real funding data (they often earn it) and a coin list that includes the losers (delisted coins).

## Every in-sample run (pooled, IS only; L/S = long/short trades; DD = pooled 1% path)
| Spec (lab name) | Mode | Override | Trades | Exp R | PF | DD % | 2x cost R | IS demo % |
|---|---|---|---|---|---|---|---|---|
| crypto-trend-donchian | swing |  | 505 (505L/0S) | +0.84 | 2.85 | -34.7 | +0.77 | 351.62 |
| crypto-capitulation-reversal | intraday |  | 119 (119L/0S) | +0.05 | 1.16 | -13.1 | -0.02 | 2.76 |
| breakout-retest-discount-v2 | swing |  | 3812 (2033L/1779S) | -0.15 | 0.59 | -110.2 | -0.33 | -55.83 |
| crypto-elliott-wave3 | swing |  | 1448 (1448L/0S) | +0.11 | 1.23 | -40.9 | +0.05 | 14.87 |
| crypto-harmonic-prz | swing |  | 474 (474L/0S) | -0.17 | 0.74 | -63.6 | -0.24 | -42.12 |
| btc-range-reversion | intraday |  | 4304 (2277L/2027S) | -0.15 | 0.64 | -99.9 | -0.31 | -81.43 |
| btc-vol-squeeze-breakout | intraday |  | 3529 (1558L/1971S) | -0.04 | 0.94 | -93.6 | -0.19 | -34.01 |
| crypto-abcd-golden-zone | intraday |  | 150 (150L/0S) | -0.02 | 0.97 | -18.6 | -0.23 | -2.12 |
| ict-sweep-cisd-poi-v2 | intraday |  | 3404 (1304L/2100S) | -0.09 | 0.81 | -96.4 | -0.18 | -55.47 |
| smc-sr-flip-poi-v2 | intraday |  | 2925 (1458L/1467S) | -0.06 | 0.92 | -90.2 | -0.19 | -7.36 |
| ict-sweep-cisd-poi | intraday |  | 9034 (4513L/4521S) | -0.20 | 0.73 | -100.0 | -0.43 | -48.91 |
| smc-sr-flip-poi | intraday |  | 8855 (4533L/4322S) | -0.21 | 0.73 | -100.0 | -0.46 | -91.03 |
| breakout-retest-discount | swing |  | 4595 (2392L/2203S) | -0.19 | 0.75 | -100.0 | -0.42 | -61.64 |
| ict-silver-bullet | intraday |  | 4292 (2178L/2114S) | -0.33 | 0.51 | -100.0 | -0.66 | -57.81 |
| ict-silver-bullet-v2 | intraday |  | 1786 (720L/1066S) | -0.30 | 0.52 | -99.6 | -0.56 | -46.96 |
| donch | swing | minsc=0 | 796 (422L/374S) | +0.44 | 2.09 | -45.5 | +0.38 | 213.21 |
| donch | swing | minsc=3 | 735 (401L/334S) | +0.48 | 2.15 | -45.3 | +0.42 | 289.63 |
| donch_long | swing | minsc=3 | 401 (401L/0S) | +0.94 | 3.04 | -25.4 | +0.86 | 285.18 |
| donch_long | swing | minsc=3 en=55 xn=20 | 269 (269L/0S) | +2.62 | 5.6 | -18.8 | +2.52 | 627.36 |
| ew3 | swing |  | 1026 (1026L/0S) | +0.13 | 1.28 | -42.3 | +0.07 | 40.91 |
| squeeze | swing |  | 307 (307L/0S) | +0.99 | 2.92 | -26.6 | +0.91 | 228.16 |
| bear_short | swing |  | 594 (0L/594S) | -0.07 | 0.84 | -52.6 | -0.12 | -7.18 |
| donch_rs | swing | minsc=3 | 266 (266L/0S) | +0.72 | 2.42 | -24.0 | +0.66 | 129.46 |
| squeeze_rs | swing |  | 149 (149L/0S) | +1.13 | 3.06 | -12.8 | +1.06 | 138.82 |
| pull4h | swing |  | 1525 (1525L/0S) | +0.04 | 1.06 | -73.3 | -0.04 | -5.59 |
| crash1d | swing |  | 184 (184L/0S) | +0.26 | 1.96 | -12.9 | +0.22 | 13.46 |
| crash1d | swing | drop=-15 | 250 (250L/0S) | +0.19 | 1.58 | -25.0 | +0.15 | 1.93 |
| rsi2d | swing |  | 546 (546L/0S) | +0.03 | 1.17 | -12.6 | +0.00 | 10.86 |
| tpull1d | swing |  | 387 (387L/0S) | +0.75 | 2.66 | -23.5 | +0.68 | 209.79 |
| donch4h | swing |  | 895 (895L/0S) | +0.55 | 1.83 | -47.5 | +0.45 | 117.06 |
| rsmom4h | intraday |  | 514 (514L/0S) | -0.03 | 0.93 | -36.0 | -0.10 | -9.4 |
| pdh1h | intraday |  | 2707 (985L/1722S) | -0.10 | 0.76 | -94.1 | -0.22 | -44.96 |
| trend4h_pb | intraday |  | 372 (372L/0S) | -0.13 | 0.71 | -44.6 | -0.20 | -8.51 |
| trend4h_bo | intraday |  | 231 (231L/0S) | -0.01 | 0.99 | -20.5 | -0.07 | 2.14 |
| mom4h | intraday |  | 2493 (1032L/1461S) | -0.05 | 0.9 | -93.9 | -0.14 | -22.31 |
| capit4h | intraday |  | 346 (194L/152S) | -0.09 | 0.83 | -38.8 | -0.16 | -14.25 |
| sweep4h | intraday |  | 1110 (382L/728S) | -0.03 | 0.95 | -56.0 | -0.15 | -21.66 |
| snap4h | intraday |  | 359 (359L/0S) | +0.16 | 1.59 | -22.2 | +0.13 | 10.82 |
| fade4h | intraday |  | 248 (0L/248S) | -0.03 | 0.94 | -23.3 | -0.08 | 0.13 |
| snap4h | intraday | bdrop=-4 | 309 (309L/0S) | +0.23 | 1.96 | -20.7 | +0.20 | 6.03 |
| snap4h | intraday | smult=3.5 | 327 (327L/0S) | +0.18 | 2.23 | -15.4 | +0.15 | 14.91 |
| snap4h | intraday | bdrop=-4 smult=3.5 | 279 (279L/0S) | +0.24 | 3.36 | -7.1 | +0.21 | 10.72 |
| fade4h_b | intraday |  | 146 (0L/146S) | -0.06 | 0.85 | -17.2 | -0.09 | -5.77 |
| rallyfade | intraday |  | 691 (0L/691S) | -0.00 | 1.0 | -45.3 | -0.09 | -7.07 |
| flush1h | intraday |  | 34 (28L/6S) | +0.27 | 2.83 | -3.7 | +0.22 | 3.14 |
| flush1h_b | intraday |  | 241 (192L/49S) | +0.17 | 1.73 | -20.4 | +0.12 | 5.53 |
| flush1h_b | intraday | smult=4.5 | 240 (191L/49S) | +0.12 | 1.69 | -16.1 | +0.08 | 1.28 |
| flush1h_b | intraday | bdrop=-3 | 188 (139L/49S) | +0.28 | 2.49 | -13.4 | +0.23 | 11.75 |
| pumpx1h | intraday |  | 442 (0L/442S) | -0.07 | 0.82 | -43.5 | -0.14 | -26.8 |
| wick15 | intraday |  | 122 (122L/0S) | +0.13 | 1.7 | -8.2 | +0.07 | 1.18 |
| rallyfade_b | intraday |  | 1785 (0L/1785S) | +0.02 | 1.06 | -57.3 | -0.06 | 9.65 |
| trap4h | intraday |  | 373 (373L/0S) | +0.06 | 1.24 | -21.3 | +0.03 | 1.18 |
| mktfade4h | intraday |  | 46 (0L/46S) | -0.16 | 0.53 | -10.6 | -0.21 | -3.35 |
| snap4h | intraday | drop=-8 bdrop=-2.5 smult=3.5 | 658 (658L/0S) | +0.06 | 1.3 | -26.6 | +0.03 | -0.07 |
| snap4h | intraday | drop=-8 bdrop=-2.5 smult=3.5 minsc=2 | 814 (814L/0S) | +0.05 | 1.22 | -32.1 | +0.02 | -4.83 |

Lab specs and logs: `scratchpad/lab-crypto/` of the 2026-11-28 session (specs/*.yaml, *.jsonl); the kept strategies are in `strategies/`.
