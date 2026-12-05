---
type: research
date: 2026-12-05
markets: [idx, crypto, us]
status: done
tags: [research, round-9, quant, arbitrage, var, drawdown, garch, sentiment, cpi, ppi]
---

# Quant concepts round 9 (2026-12-05)

Rassam sent 19 slides (merger arbitrage, pairs trading, convertible arbitrage, index rebalancing, statistical
arbitrage, volatility arbitrage, capital structure arbitrage, VaR, expected shortfall, max drawdown, beta, random
walk, geometric Brownian motion, Ornstein-Uhlenbeck, Poisson jumps, GARCH(1,1), Heston, EWMA, historical volatility)
and asked: learn them, apply them to Lemma, create or edit strategies for a higher win rate and more profit, and draw
them in the app. He then sent five research-report charts (NDX daily moves and inflation swaps, Deutsche Bank's
realised-vol shock line, Morgan Stanley hedge-fund exposure, NVDA 5-year CDS, Goldman's percentile of sentiment
indicators) and asked to read the market's direction from them and from US CPI and PPI. No file called "alpha
research report" exists on this Mac (Downloads, Desktop, Documents, vault searched), so the charts he sent were the
report. The decision is D-168.

## Verdict

- **No strategy improved.** Five concepts on the three IDX buy-stop strategies: 15 cells, none passes the design
  rule. Two market-neutral crypto stat-arb books: both lose after costs. Nothing reached a holdout look, so nothing
  was adopted and the forward test is unchanged.
- **The graphics are in the app:** Quant → Risk (new), Quant → Arbitrage (new), and the top of Quant → Macro
  (sentiment gauges and the vol-shock line). Every backtest report also gains four tail rows.
- **Direction:** none of the report-style gauges, CPI or PPI called the next 1 to 3 months on 2007-2026 data. They
  describe today: the S&P 500 is in a volatility shock, inflation is hot and accelerating, credit is calm, and
  the IHSG is 41% under its high.

## Protocol (same as round 8, fixed before any run)

Windows, pass rules and the one-look holdout are those of [[2026-12-05 Strategies round 8, new sources and structure]].
IDX design = signal bars 2018-01-01 to 2026-11-27, holdout 2015-2017. Crypto design before 2024-07-01. Builders never
read holdout rows; each left a `holdout_look.py` that refuses to run without `--i-am-the-main-session`.

## 1. IDX: the concepts on v10, Alt v4 and Calm v5

Each cell changed one thing on a parent that already enters on a buy stop. σ is the daily EWMA (λ 0.94) known at
the signal bar's close; all constants were fixed from the parent's design signals before any variant ran.

| Cell | Concept | Rule |
|---|---|---|
| J1 | Poisson jumps | Cancel the buy stop when a session opens at or above order × (1 + σ) |
| J1b | control | Cancel every gap-open fill |
| J2 | Poisson jumps | Skip stocks with many > 4σ days in the last 250 (cut at the parent's median count) |
| V1 | EWMA | Stop = k × σ × fill instead of 3 × ATR14, k matched to the parent's median stop |
| G1 | GARCH(1,1) | Take signals only when the IHSG's GARCH forecast is at or above its 3-year 33rd percentile |

Median account and drawdown over 200 reorderings (seed 7). Fail codes: 1 = account below the parent's 75th
percentile, 2 = drawdown over 1.25×, 4 = expectancy / PF / few-stocks gates, 5 = not ahead without 2021 and 2025.

| Parent / cell | Trades | Win | Exp R | PF | Account | Drawdown | Verdict |
|---|---|---|---|---|---|---|---|
| **v10** | 602 | 37.0% | +0.637 | 2.19 | +453% | 10.8% | parent |
| J1 | 542 | 37.8% | +0.570 | 2.09 | +332% | 11.9% | fail 1, 5 |
| J1b | 430 | 38.6% | +0.547 | 2.07 | +280% | 10.2% | fail 1, 5 |
| J2 | 271 | 39.9% | +0.465 | 1.90 | +142% | 9.1% | fail 1, 5 |
| V1 | 603 | 38.1% | +0.556 | 2.14 | +253% | 16.1% | fail 1, 2, 5 |
| G1 | 407 | 38.1% | +0.818 | 2.52 | +379% | 13.4% | fail 1, 5 |
| **Alt v4** | 483 | 36.4% | +0.980 | 2.60 | +378% | 14.3% | parent |
| J1 | 444 | 36.5% | +0.940 | 2.55 | +300% | 14.3% | fail 1, 5 |
| J1b | 367 | 36.0% | +1.006 | 2.65 | +267% | 18.0% | fail 1, 2, 5 |
| J2 | 138 | 36.2% | +0.511 | 1.86 | +51% | 13.2% | fail 1, 5 |
| V1 | 482 | 38.8% | +0.852 | 2.52 | +193% | 13.3% | fail 1, 5 |
| G1 | 316 | 37.3% | +1.335 | 3.20 | +303% | 11.6% | fail 1, 5 |
| **Calm v5** | 514 | 24.9% | +0.571 | 2.59 | +422% | 12.8% | parent |
| J1 | 509 | 24.8% | +0.566 | 2.58 | +424% | 12.4% | fail 1 |
| J1b | 457 | 25.2% | +0.514 | 2.44 | +272% | 16.4% | fail 1, 2, 5 |
| J2 | 152 | 23.0% | +0.192 | 1.48 | +24% | 20.9% | fail 1, 2, 4, 5 |
| V1 | 515 | 24.7% | +0.496 | 2.39 | +306% | 12.6% | fail 1, 4, 5 |
| G1 | 370 | 25.1% | +0.651 | 2.79 | +176% | 22.0% | fail 1, 2, 4, 5 |

What the table says:
- **Gap fills are the best fills, not the worst.** Round 8 flagged that 15-36% of buy-stop fills are gap opens and
  win less often. They earn more per trade: on v10 +0.852R against +0.548R for the rest, on Calm v5 +0.970R against
  +0.514R (Alt v4 is the exception, +0.897R vs +1.007R). The biggest gaps, the ones J1 cancels, average +1.17R to
  +1.43R. Never filter gap fills.
- **The IHSG GARCH gate raises the edge per trade but cuts a third of the trades,** so the account ends lower
  (v10: +0.818R against +0.637R per trade, +379% against +453%). Round 6's "near miss" stays a near miss.
- **No cell comes near a 60% win rate** (highest 39.9%). On these trend strategies the win rate is set by the trailing
  exit, not by the entry filter.
- Proofs: the research engine reproduces the official engine trade by trade (602/602, 483/483, 514/514); each measure
  was recomputed from bars up to that point at 40 random bars on BBCA, BUMI, TLKM and ANTM with 0 differences, and
  planted leaks were caught 40/40.

Files: `scripts/research/round9/idx-concepts/`, results in `data/results/research/round9/idx-concepts/`.

## 2. Crypto: two-leg statistical arbitrage on perps

Round 7 traded crypto relative value on one leg; this round traded both legs, market-neutral, with real funding on
each leg and the engine's costs (taker 0.05% a side, slippage 2 bps BTC/ETH and 10 bps others, every leg in and out).

- **S1 pairs:** Engle-Granger pairs chosen each period among the top 40 perps, enter at |z| ≥ 2, exit at the mean.
- **S2 Avellaneda-Lee:** each coin's residual from a BTC + ETH factor model, trade the s-score back to zero.

| Entries 2020 to 2024-06 | S1 pairs | S2 residuals |
|---|---|---|
| Trades | 265 | 1,855 |
| Win rate | 48.3% | 57.1% |
| Mean net per trade | −0.47% | −1.20% |
| Profit factor | 0.87 | 0.66 |
| Daily Sharpe | −0.34 | −1.35 |
| Max drawdown | −20.1% | −58.6% |
| Against 200 random books (seed 7) | 62nd percentile | 0th percentile |

- S1: once the formation window ends the pairs stop moving together. Only 23 of 265 trades exited at the mean; 123
  hit the time stop. Chosen pairs earned no more than random pairs, the same result as round 7 and the IDX pairs.
- S2: 57% of trades win, but the left tail is heavy (1st percentile −46%). Trades held 10 days or less earn +2.2% to
  +2.4%; longer ones lose (−1.9% at 10-20 days, −16% beyond 20). The worst are shorts into breakouts (AXS 2021, TRB
  2023, BNB 2021). Below every random draw: residual reversal has the wrong sign on crypto at this horizon.
- **S3, the mirror** (residual momentum, tested 2026-12-06, `s3_mirror.py`): S2's signal days with the side flipped,
  rules fixed before the run.
  - 1,855 trades, 40% win, mean net +0.77% a trade (gross +0.95%, costs 0.22%). Daily Sharpe 0.87, max drawdown
    −7.2%. At 2× costs: +0.11% a trade, Sharpe 0.12. Against random books: 100th percentile.
  - It fails the design gate: the gate needs Sharpe ≥ 1.0. Under the rule fixed first, it stops here and the
    holdout (2024-07 onward) stays unread.
  - The edge fades by year (mean net, bps): 2020 +140, 2021 +130, 2022 +57, 2023 +15, 2024 H1 +57.
  - Hold time drives it: trades held 10 days or less lose 2.75% on average (1,071 trades). Trades held 10-20 days
    make +1.5% (562). Trades held over 20 days make +15.9% (222).
  - Not independent evidence: S2's result was seen first.
- Data quirks: Binance's monthly perp archive lacks 2022-02-26..28 and 2022-04-01..02 for many perps (filled from
  daily files, 52 perps, 669 days); ICPUSDT, TLMUSDT and BNXUSDT traded for stretches with no funding record.

Files: `scripts/research/round9/crypto-statarb/`, results in `data/results/research/round9/crypto-statarb/`.

## 3. Merger arbitrage on IDX tender offers

Rules (quotes in `data/results/research/round9/merger-arb/rules_quotes.txt`): POJK 9/2018 sets a 30-day mandatory
tender opening one day after the announcement, cash within 12 days of its end, at no less than the higher of the
90-day average of daily highs and the price the bidder already paid. POJK 54/2015 voluntary tenders run 30 to 90 days.

Events: 104, each with a source URL. 70 from idx.id disclosures (from 2023-07, close to complete); 34 hand-collected
from Kontan, CNBC and Liputan6 for 2015 to mid-2023 (incomplete: no free disclosure archive before 2023-07;
idx.co.id and e-ipo.co.id refuse scripts). No cancelled deal is in the set.

Design (announced 2018-01-01 to 2026-11-27): buy at the close of the first session after the statement when below
the offer; costs buy 0.15%, sell 0.25%, 10 bps slippage a side. 91 events priced; 29 trades; 48 events were already
above the offer at entry (53%).

| Exit | Trades | Win | Mean | Median | Worst | Days held |
|---|---|---|---|---|---|---|
| A: tender at the offer | 29 | 100% | +4.10% | +1.56% | +0.27% | 42 |
| B: sell on the last tender day | 29 | 45% | +1.44% | −1.36% | −28.4% | 31 |
| A with one tick of slippage | 29 | 86% | +3.38% | +0.93% | −0.15% | 42 |

- Three deals carry exit A's mean (MENN +51%, TBIG +12%, TPMA +12%); without them, 26 trades average +1.7%.
- 17 of the 29 have no recorded outcome, and exit A assumes they completed: the 100% is partly by construction. The
  12 confirmed completions: median +1.8%.
- 9 of 29 traded under Rp 100 million a day (TPMA about Rp 11 thousand).
- Verdict: about 3 trades a year at a median +1.6% over six weeks is far below the swing target (10-15%). Not a
  strategy; at most an occasional overlay when a liquid target trades well below a mandatory offer. No version was
  frozen and the holdout was not read (2015-2017 coverage is news-only and too thin for 30 trades).
- Live feed exists: www.idx.id `GetAnnouncement` with the keyword "penawaran tender" (plain JSON GET, undocumented).
  Open on 2026-12-05, terms from the offer statements (checked 2026-12-06):
  - TRUK: voluntary, up to 15% at Rp740, estimated period 6 November to 7 December 2026, allotment 10 December,
    payment 15 December.
  - IPAC: go-private and delisting at Rp250, estimated period 21 December 2026 to 19 January 2027, payment 26 January.
  - Neither can be traded. IDX's daily summary shows zero volume for both on 2026-12-03 and 12-04.
  - TRUK last traded at 6,025 on 2026-10-21, 88% above the offer, so there is no spread to buy. IPAC last traded at
    189 on 2026-09-10, 32% under the offer.
- Data quirks: Yahoo's IDX closes are adjusted backwards without a split record (TIFA 199.388), so 2020 onward uses
  IDX's own unadjusted bars and older events use Yahoo only on the tick grid. The same tender is often filed under
  the bidder's code (TOWR for IBST), so targets were matched by name.

Files: `scripts/research/round9/merger-arb/`, results in `data/results/research/round9/merger-arb/`.

## 4. What the arbitrage panels measure (Quant → Arbitrage)

- **Pairs** (fit 2018-2023, the IDX test's rules): BBCA/BBRI Engle-Granger p 0.041 in the fit years, 0.57 since 2024;
  30% of sessions since 2024 sat outside the fitted ±2 sd band against 7% in the fit years. Over rolling two-year
  windows BBCA/BBRI was cointegrated 7% of the time, PTBA/ITMG 2%, EXCL/ISAT 1%, gold/silver 0%, NQ/ES 7%, BTC/ETH
  5%: about the rate chance alone gives.
- **Capital structure** (Moody's Baa minus the 10-year, FRED BAA10Y, 2,135 weeks since 1986, against the S&P 500):
  the index moves first and the spread follows. Correlation of the spread's weekly change with the index's return
  is −0.25 the same week, −0.19 when the index moved a week earlier, −0.16 two weeks earlier; when the spread moved
  first it is between −0.00 and +0.06 (band ±0.04). Credit does not warn ahead of equity on weekly data. ICE's
  high-yield spread keeps only three years on FRED (from 2023-12-05), so it cannot stand in for the long history.
- **Convertible arbitrage:** a worked example (bond floor plus calls by Black-Scholes, delta hedge); no IDX or
  crypto convertibles exist in free data.
- **Volatility arbitrage:** already measured in Quant → Volatility (VIX against the S&P 500's later realised vol).
- **Index rebalancing:** round 8 dropped LQ45 additions (the gain is on the first day). The concept-notes pass found
  the free LQ45 list has parsing errors (51 additions in 2021, 135 in 2026), so the "3-6 a year" count is unverified.

## 5. Risk measures (Quant → Risk, backtest reports)

- Quant → Risk shows, for any Quant asset or IDX stock: VaR and expected shortfall (historical and bell curve) with a
  breach count of the rolling 99% line and Kupiec's test, drawdown and time under water, weekly beta and its drift,
  HV21 against EWMA against GARCH, the √n rule and last year's path inside its random-walk cone.
- A 250-day historical 99% VaR is broken on about 1.3% of days even on bell-curve data, not 1%: a 1% cut read off 250
  days is noisy (measured in `tests/test_quant_risk.py`).
- IHSG today: deepest fall −65.5% (1990-1991, regained 1997-01-06, 2,421 days under water); now −40.8% below its
  high, 211 sessions under water; the deepest fall of the last 10 years is this one (−46.3% at its low).
- Backtest reports gain: VaR 95% one bar, expected shortfall 97.5% one bar, longest time under water, mean of the
  worst 5% of trades in R (`backtest/metrics.py`).
- Bots: `quant.risk_profile` (new tool) for the risk monitor and the position sizer's tail check.

## 6. Market direction from the report charts, CPI and PPI

Rebuilt from free data in `quant/sentiment.py` (percentile of each gauge in its own history since 2007, from data
known on each date; CPI and PPI dated 52 days after the 1st of the month they describe).

Today (percentile now / a month ago / three months ago, 100 = risk-on): VIX 21.7 (29 / 11 / 72); S&P 21-day realised
vol 31.1% (6 / 23 / 84); equity put/call 0.59 (70 / 51 / 71); Baa spread 1.52 (96 / 96 / 95); 10-year breakeven
2.11% (42 / 61 / 79); S&P leveraged funds net −11.9% of open interest (48 / 7 / 25); asset managers +44.5% (91 /
95 / 94); IHSG 12-month return −35.7% (3 / 3 / 7). Average 45 / 42 / 64.
Inflation: CPI 3.7% y/y (September), core CPI accelerating (+0.85 pp, 8th percentile), PPI final demand 6.5% y/y,
PPI minus CPI +2.6 pp (a margin squeeze), PPI all commodities 12.8%.
Vol shock: the S&P 500 has been above Deutsche Bank's line since 2026-11-05 (31.1% against 20.8%, z 3.6); the IHSG is
under its line (17.1% against 45.0%, high because of this year's crash).

Evidence (month-ends 2007-12 to 2026-10, terciles cut on 2007-2018, 2019-2026 out of sample, circular block
bootstrap):
- 68 tests; 1 interval excludes zero where about 3 would by chance. That one is contrarian: a high VIX percentile came
  before better S&P returns over the next 3 months (rho −0.31, n 74).
- The Average: rho −0.04 with the next month, −0.20 with the next three (interval −0.46 to +0.07). In-sample and
  out-of-sample signs agree in only 57% of tests.
- CPI and PPI rows: rho between −0.23 and +0.12 for every row, every interval includes zero. Core CPI accelerating
  against cooling, next month's S&P: +1.2% against +1.2% out of sample. The CPI release-day surprise (against the
  prior 3 months, no free consensus): rho −0.05 to +0.07, n 234.
- Vol-shock starts: next 21 sessions median +0.3% against +1.4% on all days (24 episodes, 7 out of sample).
- Data traps found: the October 2025 CPI was never published (a 12-row shift became a 13-month change; fixed with
  calendar months); 28% of CPI releases came after the 45-day lag `macro.py` assumes (up to 14 days later); first
  prints of core CPI sit about 15 percentile points from today's revised values on average.

Reading: the gauges set the size of the days, not their direction. US: wide days likely while the shock lasts, and
an inflation and margin squeeze in the background; credit is calm, but on weekly data since 1986 credit followed
equity rather than led it, so calm credit is not a sign that the selling is over. IDX: the IHSG direction ceiling of D-072 still holds
(59% at 08:45, a coin flip at 16:30); breadth stays the filter.

## Not tested

Combinations of IDX cells (none passed alone); other values of C, k or the 33rd
percentile; a market-neutral IDX book (no short leg); first-print CPI in the live panel; MSCI and FTSE rebalances.

## Files

- App: `src/edgewise/quant/risk.py`, `quant/arb.py`, `quant/sentiment.py`, endpoints `/api/quant/risk`, `/pair`,
  `/credit`, `/sentiment`; UI `ui/src/quant/Risk.tsx`, `Arbitrage.tsx`, `Sentiment.tsx`.
- Tests: `tests/test_quant_risk.py`, `test_quant_arb.py`, `test_quant_sentiment.py`, `test_metrics_tail.py`.
- Concept notes: [[Merger Arbitrage]], [[Convertible Arbitrage]], [[Index Rebalancing Effect]], [[Statistical Arbitrage]],
  [[Volatility Arbitrage]], [[Capital Structure Arbitrage]], [[Value at Risk and Expected Shortfall]],
  [[Maximum Drawdown and Time Under Water]], [[Random Walk]]; existing [[Stochastic Models]], [[Volatility Estimators]],
  [[CAPM and Beta]], [[Cointegration and Pairs]].
