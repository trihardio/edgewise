# Macro lab, round 19: futures, currencies and commodities (2026-12-22)

## Verdict
One real edge, sized like a futures fund: a broad trend-and-carry book made **11.0% a year above T-bills at 10% volatility** in the
rolling chain 2000-2026 (Sharpe 1.09, worst drawdown 23.8%). It has weakened: 4.6% a year since 2016, and **about zero in the unread window
April 2024 to December 2026**. Adding small unrelated sleeves lifts 2016-26 to 8.3% a year, but those sleeves were added after I had seen
results, and the mix is sensitive to costs. Neither is a moonshot. Expect 4-8% a year above cash at 10% volatility, not 11%.

| Above T-bills, after costs | 10% vol: a year / Sharpe / drawdown | 2016-26 | Apr 2024 on | 2x costs | Gross fixed or averaged at 1x |
|---|---|---|---|---|---|
| Trend-carry book, **WIN** | 11.0% / 1.09 / 23.8% | 4.6%, 0.49 | -0.7%, -0.02 | 8.8%, 0.89 | 1.9% a year, drawdown 10.6% |
| Macro mix, **MOONSHOT** | 10.7% / 1.05 / 18.0% | 8.3%, 0.84 | Sharpe 0.58, not clean | 6.3%, 0.65 | 1.4% a year, drawdown 2.5% |

The 10% volatility version holds about 6.5x (trend-carry, at most 17.9x) and about 7.6x (mix, my estimate from one typical rule per
family) the account in notional. In the trend-carry book two thirds of that is bonds and short rates. That is normal for futures and impossible with ETFs or a cash account. Leverage is not the edge: at 1x gross it earns under 2%.

| Mix volatility target | A year | 2016-26 | Drawdown | Chance of losing half in 5 years (resampled) |
|---|---|---|---|---|
| 10% | 10.7% | 8.3% | 18% | 0.0% |
| 20% | 21.3% | 16.0% | 33% | 0.1% |
| 30% | 31.6% | 23.0% | 47% | 1.6% |

## By year at 10% volatility, %
| | 00 | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Trend-carry | 24 | 22 | 16 | 26 | 11 | 24 | 19 | 7 | 23 | 1 | 35 | 1 | 7 | 10 | 38 | 3 | -13 | 10 | -9 | 28 | 19 | 4 | 5 | 1 | 4 | 6 | 3 |
| Mix | 23 | -5 | 8 | 27 | 24 | 13 | 18 | 5 | 18 | 6 | 39 | 14 | 2 | 3 | 6 | 11 | 4 | 25 | -5 | 23 | 5 | 7 | 1 | 10 | 12 | 22 | -5 |

Without its best year: trend-carry 10.2% a year (Sharpe 1.01), mix 9.8% (0.97).

## What was built
- **Data nobody here had used:** pysystemtrade's public futures files, 252 contracts with the real curve, some from 1970, to 28 March 2024.
  90 markets kept after dropping duplicates, sector futures and expensive ones. Returns never cross two contracts, so rolls are real.
- **After March 2024:** 67 markets rebuilt from Yahoo futures, cash indices, ECB rates and FRED yields. Against the real contracts in 2022-24
  the median weekly correlation is 0.90 (worst used 0.75).
- **Trend-carry book** (`rules.py`, `roll.py`, `book.py`): 39 forecasts (trend, breakout, carry, relative carry, momentum, value, skew, season).
  Each January their weights come from earlier years only, half pooled and half per asset class. Equal risk per class, correlation
  adjustment, 5-day smoothing, filled a full day after the signal. Frozen in `FREEZE.md` before any strategy return after March 2024 was computed (it says 41 rules; the code has 39). Round 18 had read ETFs for
  those months, so the window is unread for these futures rules, not for the markets.
- **Mix** (`mix.py`): seven families, each choosing its own rules every January, equal weight if the family made money before. It includes the
  families that failed (auctions, basis momentum, calendar spreads), so nothing was dropped by hindsight.
- **Costs:** half spread plus commission per market, two extra sides per roll, doubled for 2000-09 and tripled before 2000 (my assumption).
  T-bill interest on collateral is not counted.

## Luck checks
- Same positions held 2 to 14 years late, 200 draws: gross Sharpe median 0.38, 95th percentile 0.75, best 0.88. Real: **1.33**.
- Random sign per market, 300 draws: 95th percentile 0.51. All markets held long at 10% volatility: 6.0% a year, Sharpe 0.63, drawdown 44%.
  SPY over bills: Sharpe 0.36 (at 10% volatility 3.1% a year).
- The delay test was run on the trend-carry book only, not on the mix.
- 14 other builds gave Sharpe 1.08 to 1.27 for 2000-24. Letting January pick only the best one or five rules gave 0.70 to 0.76: spreading
  over many rules is what works. Ridge regression: 1.10-1.11, no gain.
- Cutting the data at the end of 2015 leaves 2015 positions identical, except the last two days (seasonal row for January not there yet).

## What could break it
1. The edge is fading: Sharpe 1.53 in 2000-09, 1.04 in 2010-17, 0.84 to March 2024, then about 0.
2. Without the ten best markets the Sharpe falls to 0.70. The contract list is today's, so markets that were delisted are missing.
3. Small account: whole contracts at $100,000 hold only 6 markets on average at the 10% target. Paper must allow fractions; real money
   needs roughly $300,000 or more. The rounding test left out roll costs, so its Sharpe figures (0.7 to 1.1) are too high to quote as results.
4. The mix depends on cheap fills: overnight at 2x costs goes from Sharpe 0.79 to 0.26 in its best version.
5. Basis momentum has no curve data after March 2024 and sits at zero from then on. Live carry must be built from Yahoo's listed contracts.

## Dead
- **30-year auctions, unread 2018-26:** long after, Sharpe -0.49 on TLT; short before and long after, 0.03. Ten-year: no.
- **Calendar spreads,** 52 versions: nearly all negative after costs, most negative before costs too.
- **Overnight index and metal sessions at futures costs:** Sharpe 0.51, the same as holding (0.48). Above the 200-day average 0.79, 0.26 at 2x.
- **Month-end rebalancing:** SPY against TLT, filled a day late, rolling 0.49 since 2000 but -0.03 since April 2024 and -14% in 2026. Only a sleeve.
- **Futures traders' positions (CFTC):** fading or following speculators loses; one-year hedging pressure 0.63, partly the same bet as trend.
- **Rupiah:** USD, SGD, AUD or JPY against an IDR deposit, best Sharpe 0.20. Timing gold in rupiah is worse than holding it (0.35).
- **Oil, gas and gold calendar effects:** 15 walk-forward versions; best (gasoline weekday) 0.50 over 2000-24 but 0.12 since 2018.
- **Value, one-week and one-month reversal, seasonality:** negative or about zero after costs.

## Files and rerun
279 versions in `trials.csv`. Returns: `returns_trend_carry_1x.csv`, `returns_trend_carry_vol10.csv`, `returns_macro_mix_1x.csv`,
`returns_macro_mix_vol10.csv`, `returns_month_end_rebalance.csv`. Order: `fetch_pst.py` (needs the GitHub file list in `data/tree.json`), `build.py`,
`ext_fetch.py`, `ext_rates.py`, `ext_build.py`, `run1.py`, `spread.py`, `run2.py`, `run3.py`, `book.py`, `evalbook.py`, `check2.py`, `night.py`,
`night2.py`, `events.py`, `cot.py`, `mix.py`, `final.py`, `extra.py`.
