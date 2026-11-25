---
type: moc
family: Other
tags: [moc]
updated: 2026-11-25
---
# Other frameworks: concept map

Simpler systematic strategies are the **baseline every fancy strategy must beat**. Build a few early.

## Classical / price action
| Framework | Core idea | Codify as (draft) |
|---|---|---|
| [[Wyckoff]] | Accumulation/distribution phases; spring, UTAD, sign of strength | Range detection + false break (spring) + volume confirmation |
| [[Volume Spread Analysis]] (VSA) | Effort (volume) vs result (spread) | Bar spread vs volume percentiles |
| [[Support and Resistance]] | Horizontal levels with multiple reactions | Cluster swing points within x×ATR |
| [[Volatility Contraction Pattern]] (VCP) | Successively tighter pullbacks, then breakout on volume | Decreasing pullback depth series + breakout + volume ≥ k× avg |
| [[Elliott Wave]] | 5-wave impulse, 3-wave correction; three hard rules | Zigzag pivots + the three rules (draft note, 2026-11-24) |
| [[Fibonacci Retracement]] | Pullback depth as a share of the leg | **Coded:** `fib()`, `fib_retrace()`, `fib75()`, `golden_zone()`. Measured: no clustering at fib levels on BTC 4h |
| [[Harmonic Patterns]] (XABCD) | Five swings whose leg ratios fit Fibonacci numbers: Gartley, Bat, Alternate Bat, Butterfly, Crab, Deep Crab, Cypher, Shark, 5-0 (plus AB=CD, Three Drives in the note) | **Coded and measured:** `ta/harmonic.py` names a finished pattern (`classify`, drawn on the [[IDX Daily Brief]]'s charts) and projects the completion price from four swings (`project`). IDX daily: levels with a pattern turned first 7 points more often than the same levels without one, all of it before June 2025 and none after. Not a signal |
| [[Candlestick Patterns]] | One to three bars read by body and shadows: hammer, doji, marubozu, engulfing, stars, soldiers and crows | **Coded and measured:** `candle(name)`, `body_pct()`, `shadow_ratio()`, `range_norm()`. 20 patterns on IDX daily and BTC 4h: see the note |
| [[Trend Line]] | The line through rising lows (support) or falling highs (resistance) | **Coded and measured:** `trendline('up'|'down', n)`. First returns to the line on IDX daily: no excess return after a hold or a break |
| [[Pivot Points]] | Levels computed from yesterday's high, low and close; ATR levels | **Coded and measured:** `pivot()`. R1/S1/R2/S2 reject no more often than dummy levels beside them; ATR bands are a sound range size |
| [[Chart Patterns]] | Double top/bottom, head and shoulders, cup and handle, triangles, flags, rectangles | Not coded. Objective definitions (Lo, Mamaysky and Wang 2000) and outside evidence are in the note |
| [[Dow Theory]] | Trend = higher highs and higher lows; six tenets | Not coded as such; swings and `bos_up` / `bos_down` carry it |

## Auction / profile based
| Framework | Core idea |
|---|---|
| [[Auction Market Theory]] | Markets auction to find value; balance vs imbalance (see [[Orderflow]]) |
| [[Orochi Framework]] | Paid course stacking AMT, profiles/TPO, VWAP and orderflow to answer bias, location and bias change; public claims only |

The maths behind all of these: [[Quant]].

## Systematic / quant
| Framework | Core idea | Codify as (draft) |
|---|---|---|
| [[Trend Following]] | Ride persistent moves (MA cross, Donchian/turtle breakouts) | Close > N-day high entry, ATR trailing stop |
| [[Time-Series Momentum]] | Past return predicts near-future return | Sign of 3–12 month return, vol-scaled |
| [[Cross-Sectional Momentum]] | Buy relative winners, avoid losers | Rank universe by 6–12M return ex-last month |
| [[Mean Reversion]] | Short-term extremes revert (RSI(2), Bollinger) | RSI(2) < 10 above 200-day MA, exit on close > MA5 |
| [[Pairs Trading]] | Trade the spread of cointegrated assets | Cointegration test + z-score bands |
| [[Factor Investing]] | Value, quality, momentum, low-vol tilts (stock picking) | Composite factor rank in the screener |

## Crypto-specific
| Framework | Core idea |
|---|---|
| [[Funding Rate and Basis Trades]] | Harvest extreme funding / basis; crowding signal |
| [[Narrative Rotation]] | Capital rotates between sectors (AI, L2s, memes, RWA); trade relative strength |
| [[Unlock and Event Trading]] | Supply events (unlocks, listings) create predictable pressure |
| [[Memecoin Launch Dynamics]] | Liquidity, holder growth and dev behaviour in the first hours/days |

## Indonesia-specific
| Framework | Core idea |
|---|---|
| [[Bandarmology]] | Reading broker-summary accumulation/distribution by large players; popular locally, data access is the hard part |
| [[Foreign Flow]] | Foreign net buy/sell as a driver for IDX large caps |
