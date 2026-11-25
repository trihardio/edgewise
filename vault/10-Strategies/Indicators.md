---
type: moc
tags: [moc, indicators]
updated: 2026-11-23
---
# Indicator & signal library

What retail traders, quant funds and institutional desks actually look at, grouped by what it measures.
**DSL** = usable today in strategy rules (`docs/strategy-dsl.md`). **Data** = needs a data source we haven't connected yet.
Each indicator gets its own note in `Concepts/` the first time a strategy uses it.

> [!tip] How to think about indicators
> Price is the only primary data. Every indicator is a transformation of price, volume, time, or *someone's
> positioning*. Indicators that measure the same thing (RSI and Stochastic, say) add no confluence when stacked.
> Combine **different dimensions**: trend + location + trigger + participation + positioning.

## 1. Trend & moving averages
| Indicator | Measures | Who leans on it | DSL |
|---|---|---|---|
| SMA / EMA (20, 50, 100, 200) | Direction, dynamic S/R; 200-day is the institutional line in the sand | everyone | `sma` `ema` |
| WMA / HMA / DEMA / TEMA | Lower-lag averages | retail, systematic | `wma` `hma` `dema` `tema` |
| MA crossovers (golden/death cross) | Regime change | retail, trend CTAs | `crosses_above(ema(close,50), ema(close,200))` |
| MACD (12/26/9) | Momentum of trend, divergence | retail | `macd` `macd_signal` `macd_hist` |
| ADX / DMI | Trend *strength* (not direction); ADX > 25 = trending | retail, systematic filters | `adx` `plus_di` `minus_di` |
| Supertrend | ATR trailing trend state | retail, crypto | `supertrend` `supertrend_dir` |
| Ichimoku | Trend, momentum, S/R in one system | Asian markets, crypto | `tenkan` `kijun` `senkou_a` `senkou_b` |
| Donchian channels | Breakouts (Turtle system) | trend-following CTAs | `donchian_upper/lower/mid` |
| Linear-regression slope | Trend with noise removed | quant | `linreg_slope` |
| Time-series momentum (3–12 m return) | The core CTA signal | managed futures funds | `roc(close, n)` |

## 2. Momentum & oscillators
| Indicator | Measures | DSL |
|---|---|---|
| RSI (14; RSI(2) for mean reversion) | Speed of moves, overbought/oversold, divergences | `rsi` |
| Stochastic | Close vs recent range | `stoch_k` `stoch_d` |
| Stochastic RSI ([[Stochastic RSI]]) | Where RSI sits in its own recent range | `stoch_rsi_k` `stoch_rsi_d` |
| CCI | Deviation from typical price | `cci` |
| Williams %R | Same family as stochastic | `williams_r` |
| Rate of change / momentum | Raw momentum | `roc` |

## 3. Volatility
| Indicator | Measures | DSL |
|---|---|---|
| ATR | Average range. Used for stops and sizing by almost every pro | `atr` |
| Bollinger Bands / %B / bandwidth | Volatility envelope, mean-reversion bands | `bb_upper` `bb_lower` `bb_width` |
| Keltner Channels | ATR envelope | `keltner_upper` `keltner_lower` |
| Squeeze (BB inside KC) | Volatility contraction before expansion | `squeeze` |
| Realised / historical vol | Annualised σ; vol targeting in funds | `hist_vol` |
| Implied vol, IV rank, VIX, term structure, skew | Options market's fear and pricing | Data (options) |
| Dealer gamma (GEX) | Whether market makers dampen or amplify moves | Data (options) |

## 4. Volume & participation
| Indicator | Measures | DSL |
|---|---|---|
| Volume vs average (RVOL) | Participation, conviction | `rvol` |
| VWAP (session/anchored) | The institutional execution benchmark; fair value intraday | `vwap` `avwap` |
| OBV | Cumulative volume pressure | `obv` |
| MFI | Volume-weighted RSI | `mfi` |
| Chaikin Money Flow | Accumulation/distribution | `cmf` |
| Volume profile (POC, VAH, VAL, HVN, LVN) | Where volume traded = accepted value | `poc` (POC now; VA levels later) |

## 5. Order flow ([[Orderflow]])
| Indicator | Measures | DSL |
|---|---|---|
| Delta (aggressive buys − sells) | Who is hitting the market | `bar_delta` *estimate* · true = Data (trades) |
| CVD | Running delta; divergence vs price = absorption/exhaustion | `cvd` *estimate* · true = Data (trades) |
| Footprint / imbalances / stacked imbalances | Bid × ask at every price | Data (trades) |
| Absorption, exhaustion | Passive size soaking aggression | Data (trades) |
| Order book depth, liquidity heatmap | Resting liquidity (beware spoofing) | Data (order book) |

## 6. Market structure & liquidity ([[ICT]] · [[SMC]])
| Concept | DSL |
|---|---|
| Swing highs/lows (confirmed) | `swing_high` `swing_low` |
| BOS / CHoCH / MSS | `bos_up` `bos_down` (CHoCH = first BOS against trend) |
| Liquidity sweep / stop hunt / Judas swing | `sweep_low` `sweep_high` |
| Equal highs / equal lows (EQH/EQL) | `equal_highs` `equal_lows` |
| Fair value gaps, re-entry into FVG | `fvg_bull` `fvg_bear` `in_fvg_bull` `in_fvg_bear` |
| Premium / discount / equilibrium | `premium` `discount` `range_pos` |
| Prior day / week high-low (PDH/PDL/PWH/PWL) | `pdh` `pdl` `pdc` `pwh` `pwl` |
| Kill zones, sessions, opens | `session(...)` `hour()` `weekday()` |
| Order blocks, breakers | Planned in `ta/structure.py` (definition debate noted in [[ICT]]) |

## 7. Levels
| Tool | DSL |
|---|---|
| Fibonacci retracements (0.382, 0.5, 0.618, 0.705, 0.786) and OTE (0.62–0.79) | `fib(level, n, dir)` |
| Fibonacci extensions (1.272, 1.618, 2.0) as targets | `fib_ext` |
| Classic floor pivots (P, R1–R3, S1–S3) | `pivot` |
| Round numbers, prior highs/lows, gaps | via expressions (`close % 1000`, `pdh()`) |

## 8. Statistics (quant toolbox)
| Tool | Use | DSL |
|---|---|---|
| Z-score | Distance from mean in σ; mean reversion, pairs | `zscore` |
| Percentile rank | Regime position (e.g. vol percentile) | `pct_rank` |
| Efficiency ratio | Trend vs noise filter | `efficiency` |
| Hurst exponent, half-life of mean reversion | Is it trending or mean-reverting? | planned |
| Cointegration / spread z-score | Pairs and stat-arb | planned (needs 2 symbols) |
| Correlation, beta | Portfolio risk, hedging | planned (`pf.metrics`) |
| Sharpe, Sortino, max DD, VaR/CVaR | Strategy and portfolio evaluation | backtest report |

## 9. Factors (how funds pick stocks)
Value (P/E, P/B, EV/EBITDA, FCF yield) · Quality (ROE/ROIC, margins, accruals, leverage) ·
Momentum (12-1 month return) · Low volatility · Size · Carry/dividend yield · Earnings revisions and surprise (PEAD).
Used in the **screener** presets, not bar-level rules. Data: fundamentals.

## 10. Positioning & sentiment
| Signal | Market | Data |
|---|---|---|
| Funding rates, open interest, long/short ratio, liquidations | crypto perps | `data.funding` |
| Basis / futures premium | crypto, index futures | `data.funding` |
| COT report (commercials vs specs) | futures | planned |
| Put/call ratio, options skew | US | planned |
| Short interest, days to cover | US | planned |
| Insider buying (Form 4), 13F changes | US | `filings.*` |
| Foreign net flow, broker summary (bandarmology) | IDX | `filings.idx_disclosures` |

## 11. Breadth & macro
% of stocks above 200-day MA · advance/decline line · new highs − new lows · sector rotation / relative strength ·
DXY, US 10y yield, real rates, central-bank liquidity · USD/IDR, BI rate, commodity prices for IDX resource names.

## 12. On-chain (crypto)
Exchange netflow · whale transfers · holder concentration · active addresses · stablecoin supply and exchange
inflows · MVRV · SOPR · NUPL · realised price · NVT · miner flows · token unlocks. Mostly `onchain.*` tools (Data).

## How the desk combines them (confluence template)
1. **Context**: trend/regime (MA stack, ADX, efficiency ratio, HTF structure)
2. **Location**: premium/discount, fib, VWAP/POC, PDH/PDL, liquidity pools
3. **Trigger**: sweep + MSS, FVG re-entry, breakout, oscillator divergence
4. **Participation**: RVOL, delta/CVD, OBV/CMF
5. **Positioning / catalysts**: funding/OI, insider/on-chain flow, calendar
6. **Risk**: ATR-based stop, R:R to opposing liquidity, size from `config/risk.yaml`
