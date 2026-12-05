---
type: strategy
status: backtesting
market: crypto
symbols: [BINANCE:BTCUSDT, BINANCE:ETHUSDT, BINANCE:SOLUSDT]
timeframe: 1d
yaml: strategies/crypto-trend-donchian.yaml
tags: [strategy, trend, crypto]
source: claude
updated: 2026-11-25
---
# Crypto Trend Donchian

Built 2026-11-25 because Rassam asked for market-specific strategies (IDX, NASDAQ, crypto) in the Strategy Tester. Concepts: [[Quant]], [[Volatility Estimators]].
Strategy Tester: grouped under Crypto.

## Hypothesis
Assets that went up keep going up over the next weeks. This is time-series momentum (Moskowitz, Ooi and Pedersen, 2012,
Journal of Financial Economics). In crypto, Liu and Tsyvinski (2021, Review of Financial Studies, "Risks and Returns of
Cryptocurrency") found strong time-series momentum at 1 to 4 week horizons. A 20-day channel breakout with a 10-day
channel exit sits in that window.

## Market fit
Crypto only. It trades 24/7 with no gaps or price limits, so a channel break fills near its level. Trends run longer
than in stocks. Long only: the engine tests spot pairs, perpetual funding is not modelled, and a spot short would need
margin borrowing that the engine does not charge. BTC, ETH and SOL share one factor (83% of daily variance in the vault's
8-coin measure, [[Quant]]), so three coins are about 1.4 independent bets, not three.

## Rules (signal on bar close, fill at next open)
- Long: close above `prev(donchian_upper(20),1)` (the prior 20-day high) and close above `ema(close,100)`.
- Score only (does not gate): ADX(14) above 20.
- Exit: close below `prev(donchian_lower(10),1)` (the prior 10-day low), or a 3 ATR(14) stop. No target, no time stop.
- Tunable: entry channel (20–55), exit channel (10–20).

## Result
`make backtest`, Binance spot, daily bars from 2019-01-01, long only, crypto majors costs. Out-of-sample is the last 30%
of bars. Measured 2026-11-25. Verdict on all three coins: ITERATE.

| Coin | Sample | Trades | Win % | Exp R | PF |
|---|---|---|---|---|---|
| BTC | All | 35 | 51.4 | 1.64 | 4.59 |
| BTC | In-sample | 22 | 59.1 | 2.53 | 8.39 |
| BTC | Out-of-sample | 13 | 38.5 | 0.12 | 1.24 |
| ETH | All | 35 | 51.4 | 0.93 | 2.96 |
| ETH | In-sample | 24 | 54.2 | 1.37 | 4.29 |
| ETH | Out-of-sample | 11 | 45.5 | -0.03 | 0.92 |
| SOL | All | 26 | 42.3 | 1.60 | 4.81 |
| SOL | In-sample | 19 | 42.1 | 2.20 | 6.44 |
| SOL | Out-of-sample | 7 | 42.9 | -0.04 | 0.87 |

Exp R at 2x costs (all trades): BTC 1.61, ETH 0.91, SOL 1.58.

Reports: [[2026-11-24 Crypto Trend Donchian BINANCE-BTCUSDT 1d]], [[2026-11-24 Crypto Trend Donchian BINANCE-ETHUSDT 1d]],
[[2026-11-24 Crypto Trend Donchian BINANCE-SOLUSDT 1d]].

## Lesson
Strong in-sample (the 2019–2024 bull runs) and flat out-of-sample. Only 7 to 13 out-of-sample trades per coin, far under
the gate. Costs are not the problem: 2x costs barely move the result. The three coins share one factor, so this is about
1.4 independent tests, not 3.

## Next
Get more out-of-sample trades before judging it: more coins that are not just BTC, ETH and SOL, or a longer history. Do
not tune the channel lengths on a sample this small.

## Pooled batch (2026-11-28, crypto strategy lab)
The "more coins" test from Next, run by the crypto strategy lab ([[2026-11-28 Crypto strategy lab]]): `edgewise batch
--universe binance_top --mode swing --end 2026-11-27`, job `c4b5a26c57ea`, 38 of today's 40 most traded Binance coins,
daily bars from 2018-01-01, costs with funding. In-sample 505 trades +0.84R PF 2.85; out-of-sample 228 trades +0.66R,
PF 2.35, max DD -18.9% (pooled 1% path), 2x costs +0.70R, demo account +41.3%. 6/6 gates, app grade A (84.4). Report:
[[2026-11-27 Crypto Trend Donchian BINANCE Binance top 40 swing]]. Caveats: the OOS leans on a few coins that are on
today's list because they rallied (without ZEC, XLM, XRP and HBAR: +0.09R, PF 1.17). Successor: [[Crypto Trend Donchian v2]]
(BTC filter, 3-of-5 confluences; higher OOS expectancy and demo return, same 6/6 gates, so this file is kept).

## Round 2 (2026-11-28, survivorship-free)
- clean holdout (unseen coins and years, point-in-time top 40, delisted included) 498 trades, +0.34R, PF 1.70, demo +76% (DD -32%), grade C; point-in-time 2017-2026 +0.48R, demo +292%. Survivor list to point-in-time: -0.30R. A forward-test candidate. Details: [[2026-11-28 Crypto strategies round 2, survivorship-free]].

## Concepts used (linked 2026-12-05)
From the rules' DSL calls, joined to the concept library (`config/concepts.yaml`, `python -m edgewise concepts`).
- `strategies/crypto-trend-donchian.yaml`: [[Time-Series Momentum]] · [[Breakout Entry Timing and Failed Breakouts]]
