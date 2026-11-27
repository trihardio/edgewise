---
type: concept
status: draft
family: Quant
aliases: ['Quality of earnings', 'Normalised earnings', 'Core profit', 'One-off items', 'P/E trap']
detector: edgewise.research.quality:assess
tags: [concept, quant, fundamentals, earnings-quality]
source: claude
updated: 2026-11-26
---
# Earnings Quality

## Definition
How much of a reported profit came from the business itself, will repeat, and arrived as cash. A profit that came
from a one-off gain, from an associate's books or from accruals is lower quality than the same number earned by
operations and collected. The test is run **before** any P/E is used, because a P/E on a low-quality profit is a trap.

Two cases from the memos read on 2026-11-26 ([[Analyst Report Playbook]]):
- **INOV, H1 2026.** Net profit Rp43.92B, of which Rp37.10B (84.5%) was the share of associates' profit. Pre-tax
  profit without it: operating profit 29.38 less finance cost 20.46 = Rp8.92B.
- **VIVA, FY2025.** Net profit Rp1.12T with a Rp1.27T gain from a cancelled debt facility. Without it the company
  lost about Rp147B before tax. The reported P/E was 0.6x.

## Objective detection rule
From Yahoo's statement lines for the newest fiscal year (`edgewise.research.quality.assess`):
1. `outside = (Pretax Income - Operating Income) / Pretax Income`, when pre-tax profit is positive.
2. `one_off = Total Unusual Items / Pretax Income`. Core profit = Yahoo's `Normalized Income`, or net income less
   the unusual items after 22% tax when that line is missing.
3. `associates = Earnings From Equity Interest / Pretax Income`.
4. Cash backing = cash from operations (or free cash flow) / net income.
5. The same test on the two newest quarters, so a clean year followed by a bad half is caught.
6. Flags: operating result at or below zero with a positive pre-tax profit; `one_off`, `associates` or `outside`
   at 50% or more; a positive reported profit with a core loss ("the reported P/E is a trap").
7. `P/E on core profit = market value / core profit`; "none" when core profit is at or below zero.

Checked on 2026-11-26: for VIVA the code returns one-off items Rp1.27T and pre-tax without them -Rp141B, against
the memo's Rp1.27T and -Rp147B taken from the audited report.

## Parameters
| Name | Default | Notes |
|---|---|---|
| NONOP_WARN | 25% | share of pre-tax profit from outside operations that costs one checklist point |
| NONOP_BAD | 50% | share that raises a flag and costs two points |
| TAX | 22% | Indonesia's corporate rate, used only when Yahoo has no normalised income |
| cash backing alarm | under 0.5 | the Financials panel already flags it |

## Variants and where schools disagree
- **Accruals (Sloan 1996).** Earnings made of accruals persist less than earnings made of cash flow, and prices
  behaved as if investors looked only at the total. Later work disputes the reason and reports that the return
  anomaly faded after about 2002 (abstracts read 2026-11-26; see also [[Quality and Profitability]]).
- **Beneish M-score.** Eight ratios in a probit model; a score above -1.78 marks a likely manipulator. Not built
  here: it needs receivables, depreciation and SG&A lines for two years that Yahoo often lacks for IDX, and the
  original sample excluded financial firms.
- **Equity-method income.** Under IAS 28 the investor books its share of an associate's profit in its own profit;
  cash arrives only as a dividend, which is then not income again. So associate income is real but not cash.

## Pitfalls
- Yahoo's "unusual items" misses one-offs the company booked inside operating lines, and Yahoo's operating income can
  differ from the company's own (VIVA: Rp5.65B on Yahoo, Rp25.67B in the annual report). A clean result here is not
  proof; a flag is a reason to open the filing.
- Banks report no operating-income line; the outside-operations test is skipped for them.
- No lookahead issue in the app (it shows today's statements), but the score cannot be backtested: free data has no
  point-in-time fundamentals, so "what was known then" cannot be rebuilt.

## Checked against the companies' own reports (2026-11-26)
Five flags from the sweep ([[2026-11-26 IDX earnings-quality sweep]]) were read against audited FY2025 statements.
- **Confirmed:** TPIA and BRPT (a US$1,868M bargain-purchase gain inside the pre-tax profit; without it a loss) and
  CUAN (two gains that equal Yahoo's one-off figure to the decimal).
- **Not confirmed:** INDY. Yahoo's "normalised income" was a hair under zero; the company reports a small positive
  core profit. Rule changed the same day: a core loss raises the trap flag only when the one-off part is at least a
  quarter of pre-tax profit or operations lost money (`material` in the code; test in `tests/test_research_quality.py`).
- **Lesson:** Yahoo's "unusual items" line matched the filings in every case checked. Its "operating income" is built
  from cost lines and is not the company's own operating profit (CUAN: 25.3 on Yahoo, 239.1 in the report), so the
  one-off test is the one to trust and the outside-operations share is a prompt to open the filing.

## Data required
Annual and quarterly income statement, latest balance sheet, annual cash flow (Yahoo Finance, free). Market value
from the exchange's daily file.

## Used by
- The Brief's Stock analysis tab (Financials, "Earnings quality") and the Research Analyst through `research.stock`.
- [[Bagger Readiness Score]] · [[Balance Sheet Stress]] · [[Valuation Ratios]]

## Sources (opened 2026-11-26)
- Sloan (1996), The Accounting Review, and follow-up papers: [copy](https://www.cuhk.edu.hk/acy2/workshop/June2009Wasley/1996TAR).pdf), [Lewellen and Resutek](https://faculty.tuck.dartmouth.edu/images/uploads/faculty/jonathan-lewellen/Accruals.pdf)
- [Beneish M-score](https://en.wikipedia.org/wiki/Beneish_M-score) (coefficients and the -1.78 cut-off; one source prints the TATA coefficient as 4.697, check the paper)
- [IAS 28](https://www.ifrs.org/content/dam/ifrs/publications/html-standards/english/2026/issued/ias28.html)

## Connections (2026-11-27)
- **Why it is not backtested:** the note says free data has no point-in-time fundamentals. Any future test must count every flag threshold tried. See [[Deflated Sharpe Ratio and Backtest Overfitting]].
- **Flags as filters:** the flags could become features for a go/no-go layer on top of an existing signal. That is the idea in [[Triple Barrier and Meta-Labeling]] (hypothesis, not built).
- **Where the gain hides:** quality premiums in the literature sit in small, thin stocks. See [[Amihud Illiquidity]] and [[Quality and Profitability]].
- **Veto:** a core loss with a positive reported profit (the "P/E trap" flag) can veto a P/E-based argument for any listed stock Yahoo covers, mostly IDX here. Measured: the flags were checked against audited statements ([[2026-11-26 IDX earnings-quality sweep]]; TPIA, BRPT and CUAN confirmed, INDY not, see the section above). Their link to later price returns is untested.
