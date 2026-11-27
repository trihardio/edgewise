---
type: concept
status: draft
family: Quant
aliases: ['Unusual options activity', 'UOA', 'Option to stock volume ratio', 'O/S ratio', 'Informed options trading', 'Options positioning', '0DTE', 'Deribit DVOL']
detector: edgewise.quant.optionsflow (fetchers and signals); edgewise.quant.gex for dealer gamma
tags: [concept, quant, options, orderflow, crypto, us]
source: claude
updated: 2026-11-25
---
# Options Flow

## Definition
"Flow" is the stream of option trades. Three things get called flow, and only the last one predicts in the research:
1. **Volume**: how many contracts traded. Public, free, no side.
2. **Open interest**: contracts outstanding after the day. Public, free, a stock of positions, no side.
3. **Signed, opening volume**: who bought or sold, and whether it opened a position. Needs exchange data
   (Cboe open-close files); **not free**.
**Without trade-side data, volume is not direction.** A big put print can be a fund hedging, a dealer selling, or a
speculator buying. "Unusual activity" lists on free sites rank by volume or volume/open interest and cannot say which.

## Objective detection rule
What Edgewise computes from free data (`src/edgewise/quant/optionsflow.py`), all causal:
- `trailing_rank(series, 252)` and `extremes(rank, 0.9, 0.1)` on put/call, SKEW, VVIX, DVOL and its daily change.
- Term structure state and skew state: see [[VIX Term Structure]] and [[Implied Volatility Skew]].
- Deribit option book snapshot (`deribit_book`): put/call open interest and 24h volume, 25-delta risk reversal near 30
  days. Saved by date under `data/cache/learn/optionsflow/deribit-book/`, so a daily run builds the history Deribit does
  not publish.
Not computable for free: the option-to-stock volume ratio (Johnson and So) needs per-stock daily option volume history;
Yahoo shows only today's chain, with no history and no side.

## Parameters
| Name | Default | Notes |
|---|---|---|
| rank window | 252 | trading days (crypto: calendar days, DVOL starts 2021-03-24) |
| tail | 0.9 / 0.1 | deciles |
| horizons | 5, 10, 20 days (crypto 1, 3, 7) | entry next open |

## Variants and where schools disagree
- **Informed-flow school** (Easley et al., Pan and Poteshman, Johnson and So): option volume leads stock prices,
  because leverage and short-sale costs push informed traders into options. Needs signed or per-stock data.
- **Demand-pressure school** (Bollen and Whaley 2004; Garleanu, Pedersen and Poteshman 2009 `(unverified)`): option prices move because
  dealers cannot hedge risk-free, so net buying pressure shifts implied vol. That is about option prices, not stock
  returns. See [[Implied Volatility Skew]].
- **Dealer-hedging school**: dealer hedging of gamma, vanna and charm moves the underlying. Gamma is covered in
  [[Gamma Exposure (GEX)]]. Vanna (delta change when implied vol moves) and charm (delta change as time passes) are
  Greeks by definition; the claim that their hedging flows move index prices around expiry is a practitioner claim and
  was not found tested in the peer-reviewed sources read here `(unverified)`.
- **0DTE**: Dim, Eraker and Vilkov (2024, SSRN 4692190) find 0DTE gamma does not raise index volatility, from secondary
  summaries only `(unverified)`; Cboe (an interested party) says customer flow is balanced. See the GEX note.

## Pitfalls
- Reading a put-heavy print as bearish. Same print, three owners.
- Snapshot data (Yahoo chains, Deribit book summary) cannot be back-tested; only a saved series can.
- Open interest from Yahoo is yesterday's and blank out of hours for some tickers (see the GEX note).
- The mix changed: Cboe's daily total was 4.9M contracts a day in 2018-19 and 9.4M on 2025-01-02 (one day, measured; the cause, whether 0DTE growth or wider exchange coverage, was not checked), so old fixed thresholds may not carry.
- Per-stock flow is much noisier than index flow and is hit by earnings, index events and dividends.

## Data required
Free: Cboe daily statistics (volume and OI by call/put), Cboe index CSVs, Deribit public API (`get_volatility_index_data`,
`get_book_summary_by_currency`; no key). History: DVOL from 2021-03-24 (2,072 days); Deribit book: no history, snapshots
only. Paid: signed Cboe open-close, OptionMetrics, per-strike OPRA trades.

## Evidence
| Source | Finding | Weight |
|---|---|---|
| Easley, O'Hara and Srinivas, *JF* 53(2), 1998 | Signed option volume carries information about stock prices | Peer-reviewed `(partly unverified)` |
| Pan and Poteshman, *RFS* 19(3), 2006 | Opening buyer-initiated put/call ratio predicts next-day and next-week stock returns (lowest quintile beats highest by over 40 bp next day, over 1% next week) | Peer-reviewed; needs signed data |
| Johnson and So, *JFE* 106(2), 2012, 262-286 | Lowest-decile option-to-stock volume ratio beats highest decile by 0.34% a week (19.3% annualised); explained by short-sale costs. Working paper had 1.47% a month | Peer-reviewed; abstract checked |
| Bollen and Whaley, *JF* 59(2), 2004, 711-753 | Implied-volatility changes follow net buying pressure; index put demand matters most, single-stock call demand dominates for stocks; limits to arbitrage favoured | Peer-reviewed; from catalogue records |
| Cremers and Weinbaum, *JFQA* 45(2), 2010, 335-367 | Stocks with calls richer than puts (put-call parity deviation) outperform by about 50 bp a week; weaker over time | Peer-reviewed; abstract checked |
| Alexander, Deng, Feng and Wan, *J. Financial Markets* 63, 2023 | Deribit bitcoin options: limits-to-arbitrage supply side; volatility traders drive ATM and OTM prices; directional effects strongest in 2021; Deribit increasingly aggregates informed trading | Peer-reviewed; preprint abstract only |
| Simon and Campasano, EFMA 2013 | The VIX futures basis does not forecast the change in spot VIX (2006-2011) but forecasts VIX futures returns | Working paper; abstract only |
Every one of the stock-level results uses **signed or per-stock** data. None is a result about the free market-wide
put/call ratio. Sources checked 2026-11-25 (abstracts); no full texts were available.

## Measured on Edgewise data (2026-11-25)
Script `scripts/learn_optionsflow.py`; numbers in `learn-optionsflow.json`. Method: 70/30 chronological split, entry next
open, non-overlapping samples, bootstrap 95% intervals, baseline = all days. 198 cells tried; verdicts: 146 no edge,
48 inconclusive, 4 "supports" (explained below).

**H5, crypto: Deribit DVOL against BTC (Binance daily).** DVOL history 2021-03-24 to 2026-11-24 (2,072 days); after the
252-day warm-up 1,821 ranked days. Independent top-decile episodes at 7 days: DVOL level 35, daily change 109.
| Cell (top decile) | IS | OOS | Verdict |
|---|---|---|---|
| DVOL level, next-1-day abs move | 2.69% vs 1.94% all days (n=113) | 2.52% vs 1.52% (n=54) | supports (size) |
| DVOL level, next-1-day direction | mean +0.29% vs +0.09%, hit 53% vs 50% | +0.16% vs -0.08%, hit 46% vs 49% | no edge |
| DVOL level, 3 days abs | 3.99% vs 3.48% | 4.14% vs 2.75% | inconclusive (IS covers) |
| DVOL level, 7 days | n=24 IS, n=10 OOS | small | inconclusive (small n) |
| DVOL 1-day change, 1/3/7 days, direction and size | all intervals cover baseline | | no edge |
So DVOL tells how **big** tomorrow's move is, not which way. That is volatility clustering, and it adds little to
plain realised volatility: Spearman with next-7-day absolute move was 0.135 for DVOL vs 0.094 for 14-day realised vol
in-sample, and 0.028 vs 0.006 out-of-sample (both near zero OOS). Direction after DVOL extremes: no edge at 1, 3, 7 days.
Deribit option book now (2026-11-25 15:37 UTC, 954 instruments): put/call open interest 0.81, put/call 24h volume 1.33,
25-delta risk reversal -10.9 vol points (puts richer; expiry 25 Dec 2026, 29.7 days), ATM 52.6%. A single snapshot, not a
signal. Deribit skew and put/call history is not public, so the book signal is untestable until snapshots accumulate.

**H6, put/call, term structure, SKEW and VVIX as filters for 10-day long entries in QQQ.** Common period 2009-09-18 to
2026-11-24, IS to 2021-09-15. Cost 4 bps round trip (config/markets.yaml: US slippage 2 bps a side, fees placeholder 0).
QQQ, non-overlapping 10-day holds, net of cost:
| Filter | All days IS / OOS (hit, mean) | Filtered IS | Filtered OOS | Verdict |
|---|---|---|---|---|
| equity P/C top decile | 64%, +0.78 / 58%, +0.53 | n=108, 66%, +1.22 | n=60, 62%, +0.87 (CI -0.16 to +1.85) | no edge |
| contango (VIX < VIX3M) | same | n=291, 65%, +0.64 | n=128, 59%, +0.40 | no edge |
| first contango day after 3+ backwardation days | same | n=21, 67%, +1.34 | n=5, 80%, +5.03 | inconclusive, n=5 |
| SKEW not in top decile | same | n=282, 63%, +0.79 | n=120, 59%, +0.42 | no edge |
| VVIX top decile (direction picked on IS) | same | n=77, 66%, +1.20 | n=33, 61%, +0.99 | no edge |
Average win and loss are about equal in size (+2.7% / -2.7% IS; +3.3% / -3.3% OOS), so the hit rate is the edge or
nothing; the filtered hit rate is 1 to 4 points above all days and the intervals overlap. Across a basket of nine large
Nasdaq stocks (survivorship-biased: today's winners), the fear filter lifted the 10-day hit rate in 7 of 9 stocks both IS
(median +2.7 pp) and OOS (median +3.2 pp). Those nine series share the same signal days, so this is not nine independent
confirmations; it is a lean, not evidence. The mean 10-day net return of QQQ is about +0.5% to +0.8%: far below the
10-15% net swing target, and no filter changes that order of magnitude.
Verdict: **no filter demonstrably improves long entries; the fear and VVIX filters lean positive and deserve a forward
test, not capital.**

## Used by
- [[Put-Call Ratio]], [[Implied Volatility Skew]], [[VIX Term Structure]], [[Max Pain]], [[Gamma Exposure (GEX)]], [[VIX]], [[Orderflow]]

## Connections (2026-11-27)
- **Size, not direction:** DVOL predicts the size of tomorrow's move but not its sign. That is volatility clustering, tested by [[Autocorrelation and Ljung-Box]] on squared returns (rejected for 98.2% of liquid IDX stocks in [[2026-11-27 Time-series tests on IDX]]). See also [[Volatility Targeting and Managed Portfolios]].
- **Trials:** 198 cells, 4 flagged "supports". See [[Deflated Sharpe Ratio and Backtest Overfitting]].
- **As a go/no-go layer:** the fear and VVIX filters leaned positive. Using them to decide whether to take a primary signal is [[Triple Barrier and Meta-Labeling]] territory (hypothesis; forward test first).
- **Data levels:** signed flow needs trade-level data. See [[Market Data Levels (L1 L2 L3)]].
- **Use:** context for US index and BTC trades. Measured: no filter demonstrably improved long entries; the fear and VVIX filters deserve a forward test, not capital. No IDX use.
