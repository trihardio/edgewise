---
type: concept
status: draft
family: Quant
aliases: ['Gordon Growth Model', 'Perpetuity growth', 'Terminal value', 'HIEV', 'Discounted cash flow', 'DCF', 'WACC']
detector: none (a valuation formula, not a signal)
tags: [concept, quant, fundamentals, valuation]
source: claude
updated: 2026-11-26
---
# Gordon Growth Valuation

## Definition
The value today of a cash flow that grows at a constant rate for ever: `value = next year's cash flow / (r - g)`,
with `r` the discount rate and `g` the growth rate. It is the last step of a discounted-cash-flow model (the
"terminal value"), meant for a business that has reached stable growth.

The WIFI report read on 2026-11-26 ([[Analyst Report Playbook]]) used it as the whole valuation and called it
"HIEV": 2026 forecast net profit Rp1.234T / (12% - 5%) = Rp17.63T.

## Objective detection rule
None. Edgewise does not compute a perpetuity value: the inputs are forecasts and judgement. When a report shows one,
check it with the list under Pitfalls.

## Parameters
| Name | In the WIFI report | Check |
|---|---|---|
| cash flow | 2026E net profit Rp1.234T, one broker's forecast, called "consensus" | should be free cash flow to the firm or to equity, not accounting profit |
| g | 5% "defensive" | cannot exceed the long-run growth of the economy |
| r | 12% "sector WACC" | no derivation given |

## Variants and where schools disagree
- **Damodaran's cap on g.** A stable growth rate cannot be higher than the growth of the economy the firm operates
  in, and the risk-free rate is a simple proxy for that nominal growth. He also ties growth to reinvestment:
  reinvestment rate = g / return on capital, so growth is not free.
- **Two-stage models** value the fast-growth years one by one and use the perpetuity only for the stable years after.
  That is the right form for a company whose profit is forecast to quadruple in a year, as WIFI's was.

## Pitfalls
- **Profit is not cash.** A network company in its build-out spends more than it earns. Putting accounting profit in
  the numerator values cash the shareholder will not receive.
- **A forecast in the numerator.** The whole value rests on one year's estimate (2026E profit 3.5x the 2025 estimate).
- **Sensitivity.** In the report's own table, g of 4%, 5% and 6% gives Rp15.43T, Rp17.63T and Rp20.57T: one point of
  growth moves the value by about 15%. Damodaran: the terminal value "can be made as high as you want" by moving g,
  more so as g nears r.
- **No comparison.** The report says the value is "far above" the market value and never prints the market value.
  A valuation with no market value beside it is not a conclusion.
- **Enterprise or equity?** Net profit belongs to shareholders, so profit / (r - g) is an equity value and r should
  be the cost of equity, not WACC. The report mixes the two.

## Data required
Free cash flow history, capital spending plans, the risk-free rate (Indonesia's 10-year yield), market value.

## Used by
- The Research Analyst's fundamentals subagent, as a checklist when a third-party valuation is quoted.
- [[Valuation Ratios]] · [[Earnings Quality]]

## Sources (opened 2026-11-26)
- Damodaran, terminal value and stable growth: [session slides](https://pages.stern.nyu.edu/~adamodar/pdfiles/valonlineslides/session9.pdf), [terminal value note](https://pages.stern.nyu.edu/~adamodar/pdfiles/country/TerminalValue.pdf), [The Little Book of Valuation](https://pages.stern.nyu.edu/%7eadamodar/New_Home_Page/littlebook/terminalvalue.htm)

## Connections (2026-11-27)
- No test-note link applies directly: this is a formula, not a return series. The links below are about how to read its inputs.
- **Input error:** g and r are estimates. One point of g moves the value about 15% (see the note). This is the same lesson as [[Kelly Criterion]] and [[Probability and Statistics for Trading]]: a result built on an uncertain input is only as good as that input.
- **Sensitivity is a hypothesis check:** treat each quoted valuation as one trial among many the author may have run. See [[Deflated Sharpe Ratio and Backtest Overfitting]].
- **Use:** a veto on a thesis that rests on a third-party perpetuity value with no market value beside it and accounting profit in the numerator. Any market, mostly IDX reports. Status: a checklist from one report (WIFI), not measured on returns.
