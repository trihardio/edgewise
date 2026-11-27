---
type: concept
status: draft
family: Quant
aliases: ['Obligation-adjusted EV', 'Debt-adjusted enterprise value', 'Altman Z', 'Parent equity', 'Interest cover', 'Refinancing risk']
detector: edgewise.research.quality:assess
tags: [concept, quant, fundamentals, balance-sheet, distress]
source: claude
updated: 2026-11-26
---
# Balance Sheet Stress

## Definition
How large the claims ahead of the shareholder are, and whether the business can carry them. A share is what is left
after lenders, suppliers and minority holders. When those claims are several times the market value, a small change
in the business or in the terms of the debt moves the share a lot, in both directions.

From the memos ([[Analyst Report Playbook]]): INOV's liabilities were 2.9x its market value and its short-term bank
debt (Rp543B) was twice its market value. VIVA's liabilities were 8.7x its market value, its cash covered 0.47% of
its current liabilities, and its restructured debt was 37.6x a year's cash from operations.

## Objective detection rule
`edgewise.research.quality.assess`, latest balance sheet and newest fiscal year, skipped for the financial sector:
1. `liabilities / market value`; flag above 2.
2. Owners' equity at or below zero; say so when total equity is positive only because of minority interests.
3. `cash / current liabilities`; flag under 5%. Current ratio under 1 costs a checklist point.
4. **Debt-adjusted enterprise value** = market value + total debt + minority interests - cash, divided by EBITDA
   without one-off items. Flag above 15; "none" when that EBITDA is at or below zero.
5. Years to repay = total debt / free cash flow; flag above 10, or when free cash flow is negative.
6. Interest cover = operating profit / interest expense; flag under 1.5.
7. **Altman Z''** (the 1995 version for emerging markets and non-manufacturers):
   `3.25 + 6.56*X1 + 3.26*X2 + 6.72*X3 + 1.05*X4`, with X1 working capital / assets, X2 retained earnings / assets,
   X3 EBIT / assets (taken without one-off items), X4 book equity / total liabilities. Distress under 1.1, grey
   between, safe over 2.6.

## Parameters
| Name | Default | Notes |
|---|---|---|
| LIAB_BAD | 2x | liabilities / market value |
| EV_BAD | 15x | debt-adjusted EV / EBITDA |
| PAYBACK_BAD | 10 years | debt / free cash flow |
| COVER_BAD | 1.5x | operating profit / interest |
| Z_DISTRESS, Z_SAFE | 1.1, 2.6 | Altman's published zones |

All thresholds except Altman's are Edgewise's own choices. They are printed beside each result.

## Variants and where schools disagree
- The VIVA memo adds restructured trade payables to debt ("obligation-adjusted"). Yahoo's total debt does not
  include those, so the figure here understates the claims of a company in restructuring. Read the notes.
- Enterprise value is usually taken on trailing EBITDA; here one-off items are removed first.
- The original Altman Z (1968) uses market value of equity and sales; Z'' drops sales so it works across industries.

## Pitfalls
- Altman Z'' is a ranking of accounting ratios fitted on US firms decades ago. It was 2.01 (grey) for VIVA on
  2026-11-26 while the auditor wrote of material uncertainty about going concern: other current assets inflate
  working capital. Never read the zone alone.
- For a US-dollar reporter the market value is converted at the day's rate; the ratio moves with the rupiah.
- Not tested against later returns here (no point-in-time fundamentals in free data).

## Data required
Latest quarterly balance sheet, annual income statement and cash flow (Yahoo Finance); market value from the
exchange's daily file; USD/IDR for dollar reporters.

## Used by
- The Brief's Stock analysis tab and the Research Analyst (`research.stock`).
- [[Bagger Readiness Score]] · [[Special Situations (PKPU)]] · [[Earnings Quality]]

## Sources (opened 2026-11-26)
- Altman Z'' formula and zones: [IMF working paper 19/93](https://www.imf.org/-/media/files/publications/wp/2019/wpiea2019093.pdf.md), [Altman Z-score](https://en.wikipedia.org/wiki/Altman_Z-score), [Altman in his own words, CFA Institute](https://blogs.cfainstitute.org/investor/2016/02/02/the-altman-z-score-in-edward-altmans-own-words)

## Connections (2026-11-27)
- **Tails are the point:** a highly indebted share moves a lot on small news. IDX stocks are far from normal, and tails are fatter in illiquid names (median excess kurtosis 12.4 below Rp 0.5 bn traded a day, 6.0 above Rp 50 bn, per [[2026-11-27 Time-series tests on IDX]]). See [[Fat Tails and Jarque-Bera]] and [[Amihud Illiquidity]].
- **Sizing:** a stressed name has unknown win rate and payoff, so [[Kelly Criterion]] would over-bet. Cut size or skip (hypothesis).
- **Stale prices:** thin, distressed IDX names can look mean-reverting because they do not trade. The same note says do not build fade setups on that. See [[Variance Ratio and Hurst]].
- **Veto:** two or more failed checks, or an Altman Z'' in the distress zone, can veto a long on an IDX name. Status: hypothesis. Not tested against returns (the note says so), and the note shows VIVA's grey Z'' beside a going-concern warning, so never use the zone alone.
