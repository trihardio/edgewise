---
type: concept
status: draft
family: Quant
aliases: ['Tomorrow range forecast', 'HAR range model', 'Volatility-based position sizing', 'Range-based stops']
detector: lemma.quant.range (forecast, evaluate, exceed) · sizing in lemma.portfolio.risk.range_size
tags: [concept, quant, volatility, sizing]
source: claude
updated: 2026-11-26
---
# Range Forecast

> [!important] What this is and is not
> A forecast of **how far** the next session travels (high minus low), with an 80% band. It says nothing about
> direction. Use it to set stop width and position size. It is **not** an entry signal and it has no backtested
> edge of its own: no strategy in Lemma has been tested with it yet.

## Definition
Tomorrow's direction is close to unpredictable. Tomorrow's size is not, because volatility clusters: wide days
follow wide days and quiet days follow quiet days (Mandelbrot 1963; Cont 2001). Options price this too: after a
violent day that closes flat, a 30-day option is still worth more, because the market expects the next days to
be wide as well. Lemma turns that into one number per asset: the median high-low range of the next session,
the band 80% of days should fall in, and the position size that follows from a stop set as a share of that range.

The idea came from a video on NQ (Rassam, 2026-11-26). Its claims were re-measured here before anything was built;
see "Measured" below.

## Objective detection rule
Daily bars only. `r[t] = ln(High[t] / Low[t])`. The model is Corsi's HAR (2009) applied to the log range instead of
realised variance, with the matching implied-volatility index added where one exists:

```
ln r[t+1] = a + b1·ln r[t] + b2·ln mean(r[t-4..t]) + b3·ln mean(r[t-21..t]) + b4·ln(IV[t] / 100 / √252)
```

- **Forecast** = `exp` of the fitted value: the *median* of tomorrow's `r`. As a share of price it is
  `exp(r) − 1`; in points it is that share times the last close (tomorrow's low is not known yet).
- **80% band** = the forecast shifted by the 10th and 90th percentile of the model's own past residuals. It is
  lopsided on purpose: a range cannot go below zero and has a long right tail.
- **No lookahead.** Every feature uses bars closed at the forecast time. The volatility index is the same day's
  close (VXN and VIX settle 16:15 New York, before the 17:00 futures close). Today's unfinished bar is dropped.
- **Out of sample only.** The model is refit every 21 sessions on the data up to that day, never after it. The
  first forecast comes after 1,000 sessions. Every number in "Measured" is from forecasts made this way.
- The log range is used because it is close to normally distributed and far less noisy than absolute or squared
  returns (Alizadeh, Brandt & Diebold 2002), so plain least squares behaves well on it.

Five reference models are scored beside it: tomorrow = today (naive), the 5-day mean, the 22-day mean, HAR
without the index, and the index alone.

## Parameters
| Parameter | Value | Where |
|---|---|---|
| Windows | 1, 5 and 22 sessions | `features` |
| First forecast / refit | after 1,000 sessions / every 21 | `START`, `REFIT` |
| Band | 10th to 90th percentile of residuals | `BAND` |
| Volatility index | NQ and NDX: VXN · ES and SPX: VIX · gold: GVZ · oil: OVX · none for RTY, BTC, IHSG | `ASSETS` |
| Stop distance | a % of the forecast range, set by the trader (default 50) | `range_size(stop_pct=…)` |
| Risk per trade, position cap | `risk_per_trade_pct`, `max_position_pct` | `config/risk.yaml` |

## Measured (2026-11-26, Yahoo daily bars, `python -m lemma range KEY`)
Error = average absolute miss of the forecast range, as a share of price. "Gain" = how much lower that error is
than the naive forecast's. All out of sample.

| Asset | OOS sessions (from) | Return today→tomorrow | Range today→tomorrow | 5-day | 22-day | HAR | Index only | HAR + index | Last 5 y | Band held (5 y) |
|---|---|---|---|---|---|---|---|---|---|---|
| NQ, full session | 5,503 (2005) | −0.058 | 0.672 | 17.7% | 11.2% | 20.4% | 20.8% | **23.4%** | 25.5% | 78.3% (79.9%) |
| NDX, regular session | 5,477 (2005) | −0.077 | 0.677 | 16.6% | 10.3% | 19.9% | 19.4% | **22.5%** | 26.3% | 76.8% (80.1%) |
| ES, full session | 5,587 (2004) | −0.088 | 0.698 | 15.9% | 6.4% | 18.7% | 21.3% | **23.5%** | 24.9% | 78.9% (80.1%) |
| SPX, regular session | 8,278 (1994) | −0.080 | 0.642 | 18.1% | 12.8% | 21.0% | 22.2% | **24.2%** | 23.5% | 80.6% (82.5%) |
| RTY | 1,331 (2021) | −0.092 | 0.642 | 17.1% | 13.6% | **22.1%** | n/a | n/a | 22.1% | 80.8% |
| Gold | 720 (2024) | −0.029 | 0.520 | 13.9% | 12.9% | 19.5% | 19.3% | **20.9%** | 20.9% | 80.6% |
| WTI oil | 3,886 (2011) | −0.032 | 0.668 | 16.1% | 13.0% | 21.3% | 22.3% | **23.5%** | 27.6% | 80.0% (81.3%) |
| Bitcoin | 3,423 (2017) | −0.025 | 0.535 | 12.7% | 12.8% | **21.2%** | n/a | n/a | 21.3% | 82.8% (81.4%) |
| IHSG | 6,494 (2000) | +0.125 | 0.591 | 10.1% | 7.5% | **18.1%** | n/a | n/a | 21.5% | 83.3% (85.8%) |

Every gain is significant (Newey-West t between 6.9 for gold and 25.2 for SPX).

**The video against these numbers (NQ):**
| Claim in the video | Measured here | Verdict |
|---|---|---|
| Return correlation −0.105, about 1% of variance | −0.058 (0.3%) full session, −0.077 (0.6%) regular session | Same sign, weaker |
| Volatility correlation 0.765, about 59% | 0.672 (45%) on the daily range | Same finding. The video used intraday realised volatility, a less noisy measure than one bar's range |
| Day + week + month + VXN beats naive by 24.6% | 23.4% full session, 22.5% regular session; 25.5% and 26.3% over the last five years | Confirmed |
| Model order: naive < 20-day average < VXN only < HAR < HAR + VXN | Same order, except the index alone ties HAR | Confirmed |
| The 80% band held 81.7% of days | 78.3% (79.9% over the last five years) | Close; ours runs slightly narrow over the full history |

**What the naive benchmark hides.** "Tomorrow = today" is the weakest reasonable forecast. Against the 5-day mean,
the full model is only 6 to 10% better (NQ 7.0%, ES 9.0%, IHSG 8.9%, BTC 9.8%). Most of the gain is averaging away
one day's noise; the model adds a modest, real improvement on top.

**IHSG is different.** Its returns are *positively* autocorrelated (+0.125), unlike every other asset here. The
range model still works on it (18.1%), but nothing else should be carried over from the US markets
([[IDX]]).

## How the size follows from it
`lemma.portfolio.risk.range_size` (the same numbers feed the Quant → Volatility table, the
`python -m lemma range KEY --equity …` command the bots run, and `GET /api/quant/range/size`):

1. Stop distance = `stop_pct` % of the forecast range. The % is the trader's assumption, not a model output.
2. Size = (equity × risk %) ÷ (stop points × value of one point), rounded down to whole contracts.
3. The risk % may be lower than `risk_per_trade_pct`, never higher: a higher value is cut to the limit.
4. The size is cut to `max_position_pct` of equity, measured on notional exposure (price × point value).
5. Three rows: the band's low (a calm day), the median, the band's high (a wild day).
6. "Range tops stop": how often the whole day's range is wider than the stop distance.

> [!warning] With today's placeholder limits, futures cannot be sized by risk
> One MNQ is about $52,500 of exposure and one NQ about $525,000 (close 26,276 on 2026-11-24). The 20%
> `max_position_pct` therefore allows no MNQ below about $263,000 of equity and no NQ below about $2.6 million.
> The cap binds before the risk rule on every index, gold and oil future. Whether futures should be capped on
> notional or on margin is Rassam's decision; the numbers in `config/risk.yaml` are still placeholders.

## Variants and where schools disagree
- **Realised variance from intraday bars** (Corsi's original HAR, Andersen & Bollerslev) is the better target, but
  needs years of 5-minute history. Yahoo keeps 60 days. The daily range is the free substitute.
- **CARR** (Chou 2005) models the range with a GARCH-like recursion instead of HAR lags (unverified here, not built).
- **Implied volatility as a regressor** adds information beyond past volatility (Busch, Christensen & Nielsen 2011).
  Measured here: 2 to 5 points of gain on top of HAR wherever an index exists.
- **GARCH** was tested separately at a 21-session horizon and beat "last month repeats" only on gold
  ([[Market Theories]], D-070). The two results do not conflict: this note is about the next day.
- **Volatility-managed sizing** (Moreira & Muir 2017) scales exposure by 1 / recent variance. Later work disputes
  that it survives out of sample, so this note claims better-fitted stops, not higher returns.

## Pitfalls
- **A range is not a stop-out probability.** A stop is hit only if price travels that far *against the entry*. The
  day's range bounds the noise; it does not give the odds. Those need intraday data and the entry rule.
- **Median, not mean.** Half of all days are wider than the forecast. Size for the band, not the point.
- **Event days.** The model does not know about FOMC, CPI or earnings. The volatility index carries some of that.
- **Full session against regular session.** NQ and ES here are the whole Globex day (overnight included). NDX and
  SPX are the cash index, so their bar is 09:30 to 16:00 New York only: use those for a regular-session trade.
- **Futures rolls.** Yahoo's continuous contract jumps at each roll. A day's high-low range sits inside one
  contract, so the range is clean; the close-to-close return on a roll day is not.
- **Bad bars.** Yahoo's gold futures have many flat bars (High = Low) before 2020 and IHSG before 1996, so those
  years are left out. A flat bar is dropped, never read as zero range.
- **No small-cap vol index.** Yahoo lists `^RVX` as delisted (2026-11-26), so RTY runs on realised range only, without the implied-vol term.
- **Stale last bar.** Yahoo can lag IHSG by a session; the panel prints the last bar's date.
- **The band is slightly narrow** on the index futures over the full history (77 to 79% instead of 80%).

## Not tested
- Intraday realised volatility, the video's own measure (no free long history).
- Regular-session NQ futures directly; NDX stands in for it.
- Whether sizing from this forecast improves any strategy. No backtest uses it yet.
- Stop-out odds for a given stop and entry.
- Single stocks and other crypto: the model is fitted for nine assets only.
- Open-risk, daily-loss, bucket and correlation limits: they need the open positions, which the size table does
  not see. Fees and margin are broker-specific and left out.

## Data required
Yahoo daily OHLC (`NQ=F`, `^NDX`, `ES=F`, `^GSPC`, `RTY=F`, `GC=F`, `CL=F`, `BTC-USD`, `^JKSE`) and the daily close of
`^VXN`, `^VIX`, `^GVZ`, `^OVX`. Free, no key ([[Data Sources]]).

## Used by
- Quant → Volatility → "Tomorrow's range & position size".
- Trade Planner: the position-sizer and the level-mapper read it as **sizing** knowledge (tool `quant.range`).
- No strategy yet.

## Related
[[Volatility Estimators]] (how the range measures volatility), [[VIX]] and [[VIX Term Structure]] (the implied side),
[[Portfolio Rules]] (size from the stop), [[Market Theories]] (the ledger), [[Quant]].

## Sources
- Corsi, F. (2009). A Simple Approximate Long-Memory Model of Realized Volatility. *J. Financial Econometrics* 7(2), 174–196.
- Alizadeh, Brandt & Diebold (2002). Range-Based Estimation of Stochastic Volatility Models. *J. Finance* 57(3), 1047–1091.
- Busch, Christensen & Nielsen (2011). The role of implied volatility in forecasting future realized volatility and
  jumps in foreign exchange, stock, and bond markets. *J. Econometrics* 160(1), 48–57.
- Cont, R. (2001). Empirical properties of asset returns: stylized facts and statistical issues. *Quantitative Finance* 1(2), 223–236.
- Moreira & Muir (2017). Volatility-Managed Portfolios. *J. Finance* 72(4), 1611–1644.
- All five checked on 2026-11-26 from abstracts and index records, not the full texts. Mandelbrot (1963) and
  Chou (2005) are cited from memory (unverified).

## Connections (2026-11-27)
- **Volatility clustering is the premise:** wide days follow wide days. Squared-return Ljung-Box rejects for 98.2% of liquid IDX stocks and the IHSG ([[2026-11-27 Time-series tests on IDX]]). See [[Autocorrelation and Ljung-Box]]. That test is why the size forecast works while direction does not.
- **A check on the IHSG row:** this note gives IHSG return autocorrelation +0.125 (sample from 2000). [[2026-11-27 Time-series tests on IDX]] gives lag-1 +0.037 for 2018-2026 on raw returns, and Ljung-Box on volatility-scaled IHSG returns passes (p 0.079). Different samples; keep both in mind before using the +0.125 as a direction clue.
- **Bands and tails:** the band ran slightly narrow on the index futures over the full history (77 to 79% against a nominal 80%, as the note says). Tail shape is in [[Fat Tails and Jarque-Bera]].
- **Sizing and barriers:** the forecast range feeds [[Volatility Targeting and Managed Portfolios]] and could set the width of the barriers in [[Triple Barrier and Meta-Labeling]] (hypothesis, not built). A state-based version would use [[Regime Switching Models]].
- **Use:** backs stop width and position size (never direction). Measured on nine assets including IHSG (the gain over naive is significant). No strategy has been tested with it yet.
- **Longer spans, 2026-12-24 (D-240):** the same idea from 1 day to 3 years for markets, stocks and coins: recent volatility counts up to a month, long-run volatility after that ([[2026-12-24 Forecasts from a day to three years]]).
