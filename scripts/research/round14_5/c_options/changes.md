# changes.md: workstream C (V36, round 14.5)

Written 2026-12-13. Numbers: `report.md`, `out/`. Brief rule applied: the paper rule changes only if the evidence comes from
design data alone or the change is an execution cost cut documented by Deribit. Evidence status is named on every line;
the validation window (2023-01-01 on) was already read for V36 in round 14 and was read again here for every neighbour, so
anything seen there is in-sample.

## Change 1: the paper rule stays exactly V36. No edit.
Keep: iron condor, sell 0.30 delta / buy 0.10 delta, 7 days, hold to expiry, F2 = DVOL at Friday 08:00 UTC at or above the
median of its own previous 365 days, BTC and ETH separately, 0.25% risk, kill -5R / 30+ trades below 0R, promotion flag +0.15R.
Why no edit:
- Plateau (`report.md` Task 1): all 10 neighbours positive at 1x costs in design, validation and prints; V36 is not a lone peak.
  At 2x costs in validation the whole neighbourhood is -0.081 to +0.031R (V36 +0.008R), so no neighbour is a safer place to stand.
- A design-only ranking of the nine delta cells would pick 0.35/0.15 (design +0.348R against V36 +0.257R). That is the one
  place the brief's design-data exception could apply. I do not recommend acting on it: 47 design trades on 34 entry days,
  nine cells compared, the design window has no full-loss trade in any cell (it cannot see the tail the change adds), the
  validation and prints numbers for that cell have been seen (so it cannot be called out-of-sample), at 2x costs it is
  +0.004R against V36's +0.008R, and the validation paired gain is +0.026R with a 5th percentile of -0.002R. Changing now
  would also make the paper test a test of a rule nobody had passed through the round 14 gate.
- F2 cut: 45th/55th neighbours are on a monotone slope (higher cut, higher mean R, fewer trades: validation +0.020R on
  186 trades, +0.060R on 167, +0.083R on 146). Moving the cut up is a trade-off of 12% fewer trades for +0.023R; not adopted.
Evidence status of this "no change": in-sample for the cells' validation numbers, design for the design numbers.

## Change 2 (optional, log-only, no risk): two shadow condors beside V36
At each Friday entry the paper job already reads the book summary and picks strikes by delta. Add, as log-only shadow
positions that do not count toward `paper_route` kill or promotion: (a) short 0.35 / wing 0.10, (b) short 0.35 / wing 0.15,
same F2 day, same fill rule (mark minus or plus the measured half-spread), same settlement. Measured against V36 on the same
coin-Fridays (mean R difference, week-clustered bootstrap 5th to 95th percentile):

|Shadow|design|validation|prints (engine P)|validation full-1R losses (V36 17)|max drawdown at 1% risk (V36 3.9%)|worst 3 months (V36 -2.94R)|
|---|---|---|---|---|---|---|
|0.35 / 0.10|+0.042 (+0.020, +0.062)|+0.024 (+0.010, +0.038)|+0.030 (+0.015, +0.044)|14|4.3%|-2.00R|
|0.35 / 0.15|+0.092 (+0.023, +0.153)|+0.026 (-0.002, +0.053)|+0.063 (+0.025, +0.098)|21|5.1%|-2.89R|

Purpose: the forward test then shows after 30 trades whether the 0.35 shorts keep their edge over V36 in live prices,
without changing what is being tested. Evidence status: design and validation both visible, so in-sample; shadow only.

## Change 3 (documented execution cost cut, Deribit): book the combo fee, but keep per-leg as the headline
Source: Deribit Support "Fees" (updated 2026-12-11, read 2026-12-12 19:14 UTC) and "Combo Books" (updated 2026-09-07);
quotes in `report.md` Task 2a.
Rule for the paper P&L: per-leg fee = min(0.0003 x index, 0.125 x leg fill price) per unit (unchanged). Per-leg total =
sum of the four legs (what V36's +0.060R / +0.118R used). Combo total = max(sum of the two sold legs' fees, sum of the two
bought legs' fees) (the cheaper direction pays zero). Delivery fee unchanged: per in-the-money leg
min(0.00015 x delivery price, 0.125 x intrinsic). Both totals go in the trade log; the number the stop and promotion rules
read stays the per-leg one until the position is actually entered as one ICOND combo order or one block trade.
Why not the headline: Deribit has no ICOND book listed today (BTC 88 active combos, ETH 88, none ICOND), a new book has no
resting quotes, and the fill price of a combo order has never been measured, so the discount is certain only if the fill is
at least as good as the legged paper fill.
Measured effect (V36, mean R per trade; documented cost cut, so the brief's exception applies; evidence is mechanical, not
a fitted parameter):

|Slice|per-leg fees|combo fee|change|
|---|---|---|---|
|engine M design 1x / 2x costs|+0.257 / +0.207|+0.265 / +0.223|+0.009 / +0.016|
|engine M validation 1x / 2x costs|+0.060 / +0.008|+0.072 / +0.030|+0.012 / +0.022|
|engine P prints 1x / 2x costs|+0.118 / +0.069|+0.129 / +0.090|+0.011 / +0.020|

Entry fee falls from $37.0 to $18.5 a unit (2.25% to 1.14% of 1R) because in all 167 validation trades the 12.5% cap does
not bind. Effect on the forward odds (validation pricing, 30 trades): promotion due 18.0% to 21.8%, stopped 26.1% to 22.9%.
It moves no pass or fail and does not reach the +0.15R bar.

## Not changed, and why
- Spread-skip rule (when a quoted leg spread is wider than a cut): not testable. No spread data exists before the validation
  window (prints start 2024-11-21). The paper job logs bid and ask per leg already; if Rassam wants this rule, pre-register a cut
  from the first 20 logged forward weeks, then test it on later weeks only.
- Kill rule in `config/risk.yaml` (`kill_after_trades: 30` read as "30+ closed trades, every trade"): not edited (hard limit
  file, shared by every route strategy). Fact for the lead: it stops a true +0.06R edge in 41% of simulated tests by trade
  60 and 45% by trade 100 (validation pricing), because +0.06R is only 0.7 standard errors above zero at 30 trades.
- Sizing: not changed. Worst measured: max drawdown 1.0% at 0.25% risk (3.9% at 1%), worst 3 months -2.94R, 17 of 167
  trades lost the full 1R. Expected return at 0.25% risk is about +0.6% a year of equity (validation) to +1.3% (prints).

## What to tell Rassam: expected outcome of the paper test (V36 as built, 0.25% risk, per-leg fees)
- Time: 30 trades takes about 37 weeks from an unknown start (5th to 95th percentile 28 to 49 weeks; 20 to 66 allowing for F2
  staying on or off for months). From a Friday when both coins are on, as now, history replays at a median 21 weeks (range
  16 to 53). Plan on 5 to 9 months.
- At trade 30, on validation pricing (2023-2026): 56% still running and below +0.15R, 26% stopped (23% by the average-below-
  zero rule, 3% by -5R), 18% promotion due. On prints pricing (2024-11 on): 52% / 10% / 38%. At 2x costs: 50% / 44% / 6%.
  The most likely single result is "still running, not promoted"; the next most likely is a stop (validation pricing) or a
  promotion flag (prints pricing). Which pricing is nearer the truth is the thing the forward test measures.
- Money: total R after 30 trades has a median of +1.9R (+0.5% of equity at 0.25% risk), 5th to 95th percentile -3.2R to
  +6.3R (-0.8% to +1.6%). At the validation mean the strategy earns about +0.6% a year of equity at this size.
- If left running past 30 trades the rule as coded stops it 41% of the time by trade 60 even if the validation edge is
  real; 30 trades cannot tell +0.06R from zero (95% would need about 170 trades, around four years).
- Validation edge is concentrated: +7.0R of the +10.0R came from one bear episode (2025-11 to 2026-08); validation mean's
  5th percentile is -0.010R. It made money in all four crypto bear windows of the label and was flat in the IDX bear windows
  (+0.18R in total over the 2026 IDX bear, against v10 and Alt v4 losing -0.33R and -0.34R a trade there).
