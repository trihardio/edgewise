---
type: concept
status: draft
family: Quant
aliases: ['Fed funds target range', 'EFFR', 'SOFR', 'FOMC pricing', 'Overnight funding', 'Priced Fed move']
detector: edgewise.quant.macro:policy_mid, funding_gap_bp, priced_move
tags: [concept, quant, macro, rates]
source: claude
updated: 2026-12-12
---
# Fed Policy Rates and Funding
## Definition
- **Fed funds target range**: the range the FOMC sets for overnight interbank lending (FRED `DFEDTARU`, `DFEDTARL`).
  Every other dollar rate is priced off it. Raising it makes borrowing dearer and lowers what future earnings are worth
  today; cutting does the reverse.
- **EFFR** (effective fed funds rate, `EFFR`): what banks actually paid each other overnight. It should sit inside the
  range. Drifting to the top of the range means bank reserves are getting scarce.
- **SOFR** (`SOFR`): the cost of overnight cash with Treasuries as collateral. Most US loans and derivatives are priced
  off it.
- **Funding gap = SOFR − EFFR, in bp**: secured cash should cost less than unsecured. SOFR above EFFR for weeks means
  collateralised cash is scarce (funding strain). Month-ends and quarter-ends spike for one or two days on their own,
  so do not read a single day.
- **Priced Fed move, 1 year = 1-year Treasury yield (`DGS1`) − EFFR**: what the bill market expects the policy rate to
  average over the next year, against today. Negative means cuts are priced. This is a free proxy for FOMC pricing
  (CME FedWatch and fed funds futures are not free to read here, and Edgewise uses free data only). Bills carry their own spread to
  fed funds, so a value under 0.25 points does not tell a cut from noise.

## How they fit together (source: a "macro in 60 seconds" explainer Rassam shared, 2026-12-11)
None of these is read alone. Rising yields, fewer cuts priced and sticky inflation make a restrictive backdrop for
equities, and the long-duration Nasdaq feels it more than the S&P 500. Falling yields, cooling inflation and more cuts
priced make a supportive one. This is context for the [[World Week Report]], not timing.
For Indonesia the route is indirect: US rates and the dollar ([[Dollar and Emerging Markets]]) move USD/IDR and foreign
flow into IHSG. Bank Indonesia's own rate is not in this panel.

## Measured (2026-12-12, FRED, weekly points 2001-01 to 2025-12, 1,247 weeks)
Priced Fed move against the EFFR the next year actually averaged, minus today's EFFR:
- correlation 0.79 (2001-2012: 0.78, 2013-2025: 0.83); mean error −0.12 points (2001-2012 −0.26, 2013-2025 +0.02);
  mean absolute error 0.36 points.
- When it priced 0.25 points or more either way (549 weeks), the direction was right 85.6% of the time. When it priced
  less (698 weeks), the median actual move was 0.07 points.
- Weekly points with a one-year horizon overlap, so there are about 25 independent years, not 1,247 cases.
- It forecasts the **Fed**, not stocks. Its link to ES/NQ, IHSG or BTC returns was **not tested**. The same holds for the
  target range, EFFR, SOFR and the funding gap. [[Market Theories]] and D-168 found that
  the other macro gauges here have no 1 to 3 month direction edge.

## Where it lives
Quant → Macro panels (`/api/quant/macro`), and `quant.macro` (snapshot fields `fed_target_lo_pct`, `fed_target_hi_pct`,
`effr_pct`, `sofr_pct`, `sofr_minus_effr_bp`, `priced_1y_move_pp`) for the rates-fx bot. Publication lag: one day for
all four series (New York Fed reference rates come out 08:00-09:00 ET the next business day). See [[Yield Curve]],
[[Liquidity and Credit]], [[Real Yields and Gold]].
