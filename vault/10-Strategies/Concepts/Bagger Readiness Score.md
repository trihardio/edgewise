---
type: concept
status: draft
family: Quant
aliases: ['Readiness checklist', 'Road to Bagger', 'Component rating', 'Multibagger checklist']
detector: edgewise.research.quality:assess
tags: [concept, quant, fundamentals, checklist]
source: claude
updated: 2026-11-26
---
# Bagger Readiness Score

## Definition
A checklist that grades a stock on a few dimensions and adds the grades, so the reader sees at a glance which parts
of the case are proven and which are hope. The two "Road to Bagger" memos use it ([[Analyst Report Playbook]]):
VIVA scored 13 of 35 on seven dimensions of 5 points each (37%, "speculative"); INOV was rated 6.2 of 10 on eight
dimensions.

It is a way to **read** the checks, not a signal. Nothing here shows that a higher score is followed by a higher
return.

## Objective detection rule
`edgewise.research.quality.assess` scores each dimension it has data for from 1 (weak) to 5 (strong):

| Dimension | Rule |
|---|---|
| Growth | revenue change in the newest fiscal year: under -10% = 1, to 0% = 2, to 10% = 3, to 20% = 4, above = 5 |
| Operating margin | under 0% = 1, to 5% = 2, to 10% = 3, to 20% = 4, above = 5 |
| Earnings quality | 5, less 2 if half or more of pre-tax profit is from outside operations or one-off, less 1 if a quarter or more, less 1 if cash backing is under 0.5, less 1 if free cash flow is negative; 1 if operations or core profit lost money ([[Earnings Quality]]) |
| Balance sheet | 5, less 1 for each failed stress check; 1 if owners' equity is at or below zero ([[Balance Sheet Stress]]); not scored for banks |
| Valuation on core profit | P/E on profit without one-off items: under 8 = 5, to 12 = 4, to 18 = 3, to 30 = 2, above or no core profit = 1 |
| Technical | close against its 20- and 50-session averages: below both = 2, above one = 3, above both = 4, above both with the 20 over the 50 and within 15% of the 250-session high = 5; below both and more than 50% under the high = 1 |

A dimension with no data is left out and the maximum shrinks with it. The memos' judgement dimensions (business
franchise, governance, catalysts) are **not** scored by code; the Research Analyst writes them with evidence.

## Parameters
The cut points in the table. They are Edgewise's own choices, adapted from the two memos.

## Variants and where schools disagree
- The memos weight dimensions by judgement. INOV's printed 6.2 is not the plain average of its eight scores (that is
  5.7), and the weights are not given. Edgewise uses equal weights and prints every dimension so the reader can
  re-weight.
- Piotroski's F-score (nine yes/no accounting tests) is the published relative of this idea; see
  [[Quality and Profitability]].

## Pitfalls
- **Not tested.** Free data has no point-in-time fundamentals, so the score cannot be backtested. It must never be
  used as an entry reason.
- A high score on a stock in a weak market still loses: [[Market Breadth]] decided the outcome of every long setup
  measured on IDX.
- The technical dimension is the only one that changes daily; the others move a few times a year.

## Evidence
- The memos' own outcomes by 2026-11-25 ([[2026-11-26 Scorecard of the reference reports' calls]]): INOV (rated 6.2
  of 10, "speculative accumulation") was +14.6% from 137 while the index fell 15.4%, and touched its base target of
  175 on 20 November (high 191) after one close below the 118 support; VIVA (13 of 35, "watchlist,
  wait for proof") was -33.3% from 42. Two stocks are an anecdote, not a test. What can be said: the memo that
  graded low also told the reader not to buy.
- VIVA scored by Edgewise on 2026-11-26: 10 of 30.

## Data required
Yahoo Finance statements; the exchange's daily prices.

## Used by
- The Brief's Stock analysis tab (Financials, "Readiness checklist") and the Research Analyst.
- The Screener, as a description of a shortlisted name, never as a filter that creates the shortlist.

## Connections (2026-11-27)
- **Fat tails:** the technical grade reads closes against averages. In [[2026-11-27 Time-series tests on IDX]] all 165 liquid IDX stocks reject normality (median excess kurtosis 6.8), so one gap day can move a grade. See [[Fat Tails and Jarque-Bera]]. Read the grade as a snapshot, not a trend.
- **Trials:** the cut points are Edgewise's own choices. If the score is ever backtested, every cut point tried counts as a trial. See [[Deflated Sharpe Ratio and Backtest Overfitting]] and [[Probability and Statistics for Trading]].
- **Breadth of bets:** six dimensions that move together act like fewer than six independent checks (hypothesis, not measured). The idea is in [[Fundamental Law of Active Management]].
- **Overlap with a tested idea:** the top technical grade (within 15% of the 250-session high) is close to [[52-Week High Anchoring]]. That idea is measured only as the 52-Week High strategies, not as a grade.
- **Veto, not confirm:** a low Earnings quality or Balance sheet grade can veto a long on an IDX small cap. Status: hypothesis. The note says the score cannot be backtested (no point-in-time fundamentals), so it never confirms an entry.
