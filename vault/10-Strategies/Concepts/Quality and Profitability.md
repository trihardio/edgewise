---
type: concept
status: draft
family: Quant
aliases: ['Gross profitability', 'ROE', 'ROIC', 'Piotroski F-score', 'Accruals', 'Quality minus junk', 'Sloan accrual anomaly']
detector: none yet (needs point-in-time fundamentals, see Data required)
tags: [concept, quant, fundamentals, quality]
source: claude
updated: 2026-11-25
---
# Quality and Profitability
## Definition
Quality means the business earns a lot per unit of capital, with stable and cash-backed profit and modest debt.
- **ROE** = net income / shareholders' equity. **ROIC** = operating profit after tax / (debt + equity - excess cash).
- **Gross profitability** (Novy-Marx) = (revenue - cost of goods sold) / total assets.
- **Accruals** (Sloan) = earnings not backed by cash. Cash-flow version: (net income - operating cash flow) / average total
  assets. High accruals mean profit is booked before cash arrives.
- **Piotroski F-score** counts 9 yes-or-no signals (0 to 9): profitability (ROA above 0, operating cash flow above 0,
  ROA rising, cash flow above ROA), leverage and liquidity (long-term debt ratio falling, current ratio rising, no new
  shares issued), and operating efficiency (gross margin rising, asset turnover rising). I confirmed only that it is a
  9-signal, one-point-each score; the exact list is from memory (unverified).
- Also: growth, leverage and dilution (share count growth), pricing power (stable or rising gross margin).
## Objective detection rule
At date t, with filings public by t only (filing date, not period end):
- `gp_assets = (revenue_ttm - cogs_ttm) / total_assets_latest`.
- `accrual = (net_income_ttm - cfo_ttm) / mean(total_assets, total_assets one year earlier)`.
- `F-score = sum of the 9 signals` using this year against last year from the filed statements.
- Rank within a universe that existed at t. High quality = top third or fifth of `gp_assets`; low accrual = bottom fifth.
Banks need other measures: ROE, net interest margin, non-performing loans, capital adequacy ratio, cost of credit (see
[[IDX Stock Analysis Metrics]] and `idx_company.py`). Gross profit does not apply to them.
## Parameters
| Name | Default | Notes |
|---|---|---|
| Profit window | trailing 4 quarters | |
| Bucket | top and bottom quintile | Literature uses 30% or deciles |
| Filing lag | actual filing date | Never the period end date |
## Variants and where schools disagree
Gross profitability against ROE against ROIC against a composite (QMJ). Whether quality is a priced risk factor or a
mispricing. Whether it works after costs among large caps (the F-score gain is reported strongest in small, low-turnover
stocks with no analyst coverage).
## Pitfalls
- Restated or revised statements: use the first-filed figure.
- ROE is inflated by debt and buybacks. Look at ROIC and leverage with it.
- Cyclicals show peak ROE at the top of a cycle (coal, nickel, CPO). Average over the cycle.
- A single cash-flow quarter is noise; accruals work on a full year.
- The tradeable gain in the papers sits in the small, illiquid end of the market, where Edgewise would pay wide spreads.
  On IDX, lot size and the auto-reject limits add friction (see [[IDX]]).
## Evidence
- Novy-Marx (2013), "The Other Side of Value: The Gross Profitability Premium", Journal of Financial Economics 108(1): 1-28.
  Gross profits to assets predict cross-sectional returns about as well as book-to-market; profitable firms earn higher
  returns despite higher valuation ratios; controlling for it explains most earnings-related anomalies. Read the abstract
  summary on the NBER (No. 15940) and RePEc records.
- Piotroski (2000), "Value Investing: The Use of Historical Financial Statement Information to Separate Winners from
  Losers", Journal of Accounting Research 38 (Supplement). Applied to high book-to-market firms, the F-score separates
  winners from losers, which suggests the market underreacts to historical financial information; the benefit is
  concentrated in small and medium firms, low-turnover firms and firms with no analyst following. Secondary summary and
  university pages; the paper itself not read.
- Sloan (1996), "Do Stock Prices Fully Reflect Information in Accruals and Cash Flows about Future Earnings?", The
  Accounting Review 71(3): 289-315. Earnings persist less when accruals are large; prices behave as if investors fixate on
  earnings; high-accrual firms earn negative and low-accrual firms positive abnormal returns, concentrated around future
  earnings announcements. Read from search summaries of the abstract and a Berkeley Haas item.
- Asness, Frazzini and Pedersen (2019), "Quality Minus Junk", Review of Accounting Studies 24(1): 34-112. A long quality, short
  junk portfolio earned high risk-adjusted returns in the US and 24 other countries; the price paid for quality varies
  over time. Abstract fragments only.
- Hou, Xue and Zhang (2020), Review of Financial Studies 33(5), see [[Valuation Ratios]]: most anomalies fail when microcaps
  are down-weighted. Treat published sizes as upper bounds.
## Measured on Edgewise data (2026-11-25)
NOT TESTED, for the reasons in [[Valuation Ratios]]: no free point-in-time fundamentals and no point-in-time universe, a
30-stock list of survivors is too small and biased, and the free Yahoo statements run only about 4 years. What would be
needed: point-in-time statements with filing dates for every listed name (EDGAR XBRL for the US; none free for IDX),
delisting returns, monthly quintile sorts with a filing lag, then the IS/OOS split and the 95% intervals used elsewhere.
## What a swing trader can use versus quarters
Swing trader: quality is a filter on risk, not a signal. A name with falling cash backing, rising share count and
heavy debt is a poorer place to hold a breakout through earnings. This is a judgement, not a tested rule. Over
quarters: the literature says quality is rewarded, especially the cash-backed kind. The research bot already checks the
cash-backing items for IDX (`agents/research/subagents/fundamentals.md`).
## Data required
Point-in-time statements (revenue, cost of goods, net income, operating cash flow, total assets, debt, shares) with
filing dates, prices, delistings.
## Used by
- `agents/research/subagents/fundamentals.md`, `src/edgewise/research/idx_company.py` (cash-backing checks). Not a signal.
- Related: [[Earnings Surprise and Drift]], [[Valuation Ratios]].

## Connections (2026-11-27)
- **Where it pays:** the published gain sits in small, thin stocks. See [[Amihud Illiquidity]]. On IDX that is the part Edgewise pays wide spreads on.
- **Trials:** Hou, Xue and Zhang (cited in [[Valuation Ratios]]) show most anomalies fail when microcaps are down-weighted. See [[Deflated Sharpe Ratio and Backtest Overfitting]].
- **Breadth:** quality, value and momentum are partly separate bets. Counting them is [[Fundamental Law of Active Management]] (hypothesis).
- **Veto:** falling cash backing, rising share count and heavy debt can veto holding a breakout through earnings. See [[Earnings Quality]]. Status: judgement, not tested (no point-in-time data). IDX (cash-backing checks run in `idx_company.py`) and US.
