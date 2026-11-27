---
type: concept
status: draft
family: Quant
aliases: ['P/E', 'P/B', 'EV/EBITDA', 'Earnings yield', 'Book-to-market', 'CAPE', 'Value factor']
detector: none yet (needs point-in-time fundamentals, see Data required)
tags: [concept, quant, fundamentals, valuation]
source: claude
updated: 2026-11-25
---
# Valuation Ratios
## Definition
A valuation ratio divides a price by something the company earns or owns.
- P/E = price / earnings per share. Earnings yield = 1 / (P/E) = earnings per share / price.
- P/B = price / book value per share. Book-to-market = 1 / (P/B).
- EV/EBITDA = (market cap + debt - cash + minority interest) / earnings before interest, tax, depreciation and
  amortisation. It ignores capital structure, so it compares companies with different debt.
- Dividend yield, free cash flow yield, and the cyclically adjusted P/E (CAPE, price over a 10-year average of earnings).
Cheap on these ratios is called value. Value is slow. It is a bet that a gap between price and fundamentals closes over
years, not weeks.
## Objective detection rule
For a stock at date t using ONLY filings public by t:
- `earnings_ttm` = sum of the last four reported quarters, each counted only after its filing date.
- `book_value` = the latest balance sheet already filed.
- `P/E = close_t / (earnings_ttm / shares_t)`; `P/B = close_t / (book_value / shares_t)`.
- `EV/EBITDA` uses net debt from the same filed balance sheet.
- Rank within a universe that existed at t (including delisted names). Cheap = lowest third or fifth of the rank.
Today's ratios from `yfinance` `Ticker.info` are for today only. They must not be used to test the past.
## Parameters
| Name | Default | Notes |
|---|---|---|
| Earnings window | trailing 4 quarters | Use a 5-year average for cyclicals (coal, nickel, CPO) |
| Bucket | lowest quintile | Literature uses deciles or quintiles of thousands of stocks |
| Reporting lag | per filing date | US 10-Q is due 40 to 45 days after quarter end; IDX has its own deadlines |
## Variants and where schools disagree
Value investors use P/B and P/E; quant desks prefer book-to-market and cash-flow ratios; practitioners add EV/EBITDA.
Aggregate market valuation (CAPE, earnings yield against the 10-year yield) is a different question from single-stock
cheapness. Another dispute: whether cheap stocks earn more because of risk (distress) or because of mispricing.
For banks use P/B against ROE (see [[IDX Stock Analysis Metrics]]); EV/EBITDA is meaningless for a bank.
## Pitfalls
- A low P/E can be a bad business (a value trap) or peak earnings (coal, nickel, CPO at the top of the commodity cycle).
- Negative earnings give a meaningless P/E. Use earnings yield and treat negatives explicitly.
- Using today's ratio in a back-test looks ahead twice: the price moved because of the news the ratio now holds, and the
  data were not known then.
- Accounting differences: IDX and US books differ. A dollar reporter's rupiah figures need a stated exchange rate.
- Valuation ratios barely move in a trade horizon of days to weeks. Price moves faster than the ratio's meaning.
## Evidence
- Fama and French (1992), "The Cross-Section of Expected Stock Returns", Journal of Finance 47(2): 427-465. For 1963 to 1990
  size and book-to-market equity together give a simple and strong description of average US returns; beta had no
  explanatory power once size was allowed for; the combination seemed to absorb leverage and earnings-price ratios.
  Checked against the abstract on RePEc and the CAS listing.
- Campbell and Shiller (1998), "Valuation Ratios and the Long-Run Stock Market Outlook", Journal of Portfolio Management
  24(2): 11-26. Checked only through the abstract of the 2001 update (NBER No. 8221): price-earnings and dividend-price
  ratios forecast price changes, not earnings or dividend growth; US annual data 1871 to 2000 and 12 countries since 1970.
  The 1998 article text itself I did not read.
- Hou, Xue and Zhang (2020), "Replicating Anomalies", Review of Financial Studies 33(5): 2019-2133. Using NYSE
  breakpoints and value-weighted returns, about 65% of 452 anomalies fail the usual significance test and 82% fail a
  stricter multiple-testing threshold; the ones that replicate are smaller than first reported. Read the RePEc abstract.
  Caution on any single-ratio rule, including the ones in this note.
- The ratio-level evidence is about long horizons and large cross-sections of stocks. None of it says a ratio helps for
  a days-to-weeks trade.
## Measured on Edgewise data (2026-11-25)
NOT TESTED. H7 asked for a valuation test only if free point-in-time data exist. They do not, honestly:
- `yfinance` gives today's ratios and only about 4 annual and 8 quarterly statements. Using them on past dates would
  look ahead, so I did not.
- SEC EDGAR company facts carry filing dates (from memory, not checked this session), so point-in-time US ratios for
  individual names could be built. But a valid test needs a point-in-time universe including delisted stocks, and a
  quintile sort needs hundreds or thousands of names. A hand-picked list of 30 current large caps is survivor-biased (the
  winners that stayed big) and far too small, and it would test "were big winners cheap", not value.
- IDX has no free point-in-time filings feed.
What would settle it: a point-in-time database (Compustat, Sharadar or similar, paid) or a full EDGAR XBRL build for all
listed names including delistings, monthly sorts with a filing lag, and the IS/OOS split used here.
## What a swing trader can use versus quarters
Swing trader: almost nothing. Use valuation as a veto (avoid buying a loss-making name on a pure technical signal) and
as context for how far a trade may run. Over quarters and years: valuation is the input that matters, together with
quality. See [[Quality and Profitability]].
## Data required
Point-in-time statements with filing dates, shares outstanding as of filing, prices, delisting returns.
## Used by
- `agents/research/subagents/fundamentals.md` (valuation vs own history and peers). Not a signal.
- Related: [[Earnings Surprise and Drift]], [[IDX Stock Analysis Metrics]], [[US]].

## Connections (2026-11-27)
- **Trials:** Hou, Xue and Zhang show most published anomalies fail strict thresholds. Any future ratio sort must report trials. See [[Deflated Sharpe Ratio and Backtest Overfitting]].
- **Persistent series:** a valuation ratio changes slowly. Testing it against returns is the kind of question [[Stationarity and Unit Roots]] raises (spurious fit on persistent series). Not run here (hypothesis).
- **Use:** a veto on buying a loss-making name on a pure technical signal, and context for how far a trade may run. Status: not tested (no point-in-time data). IDX and US; banks use P/B against ROE.
