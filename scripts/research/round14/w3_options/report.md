# W3: selling defined-risk option premium on BTC and ETH (Deribit), round 14

Saved by the lead from the agent's hand-back (the agent could not write this file), 2026-12-11. Supporting files:
`PREREG.md` (deviations D1-D4), `stage2.md`, `finalists.md` (chosen on design only), `PAPER_SPEC.md`; numbers from
`out/`.

## Verdict
Selling premium every week does not pay after costs: all 18 always-sell versions lost in validation (2023-01 to
2026-12): put spreads, call spreads, condors, 7d and 28d, with or without TP50/SL2x: mean R −0.017 to −0.090. Regime
switching and the IV−RV>5 filter are negative too. One filter held in both periods: sell only when DVOL is at or above
its own trailing 365-day median (F2). Of the three F2 finalists (out of 38 versions), **V36 passes** the paper-route
rule; V21 and V22 fail.

## Novelty
Nothing in the repo had sold crypto option premium. `2026-12-05 Gamma scalping, measured` tested the mirror trade
(long SPY straddles, lost 81-83% of the time); the Volatility Arbitrage note has no trades; `challengers.py` uses DVOL
as a direction forecaster. None of the W3 rules is a regime-filtered child of a family that failed a held-back look.

## Data (verified 2026-12-11; Deribit public API, no key)
- Delivery prices: daily 08:00 fixings, continuous from 2020. DVOL hourly from 2021-03-24 (both coins). Perpetual
  hourly from 2019-03; funding from 2021-01. `get_instruments`: inverse option minimum 0.1 BTC / 1 ETH; commission
  0.0003.
- Prints: history.deribit.com `get_last_trades_by_currency_and_time` with include_old. Earliest trade 2024-11-21
  00:00 UTC; earlier windows return nothing, by currency and by instrument. Fetched the hour after each Friday 08:00,
  2024-11-22..2026-12-11, 216 coin-Friday files.
- Tardis free first-of-month `deribit/options_chain` (full book from 2019-06): quota closed after 3 files ("This
  account has reached its data transfer limit.", retryAfter 2,591,289 s); only 2019-06/07/08 kept. Not worked around.
- Fees (Deribit "Fees", read 2026-12-11, in the browser pane via the www.deribit.com/kb redirect; support.deribit.com
  returned 403 to curl): options 3/3 bp of the underlying, capped at 12.5% of the premium; delivery 0.015%, capped at
  12.5% of value; daily options pay 0%; combo discount zeroes the cheaper direction's legs (not assumed).
- Sanity: no fixing gaps from 2021; error payloads rejected before caching.

## Pricing
- **Engine M** (model, primary): weekly Fridays 2021-04-02..2026-12-04. Black-76 on a forward (spot × 7-day funding
  carry); IV = DVOL(08:00) × k(side, |Δ|, tenor), one pooled k table per coin from the 2024-11..2026-12 prints (mark IV
  from vega-adjusted trade IV, parity forwards); half-spread = median of the prints' |price − mark| / mark; daily marks
  from the same model.
- **Engine P** (real prints, hold versions only, 2024-11-22..2026-12-04): each leg priced from its expiry's mark-IV
  smile in that hour, filled at mark ∓ the measured half-spread, settled at the delivery price.
- Checks: V36 on matched coin-Fridays: engine M credit = 0.98× engine P's; mean R 0.114 vs 0.118; same sign on 94% of
  trades. Exact-instrument test, 7d: model/marks 0.98-1.12 on short legs, 1.08-1.22 on wings (the model over-prices
  wings, so its credit errs low). k at 0.20Δ moved 0.89-1.07 across half-years; put skew richer in bear (1.02 vs 0.94
  in bull). A VIX-style index on today's live book reads 6-8% above DVOL. The 2019 smile was flatter: inconclusive.
  Every version reports haircut0, the credit cut that takes its mean R to zero.
- Funding vs parity basis: BTC 3.4% vs 4.3%/yr, ETH 1.1% vs 3.5%/yr, correlation 0.71-0.76; negligible at 7d.
- Half-spreads, BTC, under 10 days: |Δ| 0-.04 21%; .04-.08 8.6%; .08-.15 6.5%; .15-.25 4.6%; .25-.40 3.0%. Over 10-60
  days about a third of that. ETH similar.

## What ran
Engine M 112,032 trades (every day 08:00 for the random control; Fridays × 3 cost variants for the versions); engine
P 3,244 trades; 38 versions (34 stage 1, 4 stage 2). 1R = max width − credit + entry fees + worst delivery fees. 2x
costs = 2x fees and 2x half-spread. Bootstrap clustered by week (4-week blocks for 28d). Controls: 200 draws of random
days in the same regime, and the always-sell parent.

## All versions (mean R (win% / break-even%); validation 2x costs; engine P mean R)

|V|Rule|Design|Validation|Val 2x|P|
|---|---|---|---|---|---|
|V01|PCS .20/.05 7d F0 hold|−0.002 (86/86)|−0.017 (85/88)|−0.034|−0.027|
|V02|CCS 7d F0|+0.013 (89/86)|−0.044 (84/90)|−0.058|+0.010|
|V03|IC 7d F0|+0.011 (78/76)|−0.058 (72/80)|−0.088|−0.022|
|V04|PCS 28d F0|−0.002 (82/82)|−0.017 (83/85)|−0.026|−0.043|
|V05|CCS 28d F0|−0.003 (89/90)|−0.066 (82/91)|−0.072|−0.001|
|V06|IC 28d F0|−0.016 (73/76)|−0.090 (67/79)|−0.103|−0.062|
|V07|IC .10/.03 7d|−0.010 (90/92)|−0.056 (83/92)|−0.081|−0.039|
|V08|IC .30/.10 7d|+0.047 (68/63)|−0.051 (61/66)|−0.100|−0.008|
|V09|IC .10/.03 28d|−0.005|−0.078|−0.091|−0.063|
|V10|IC .30/.10 28d|−0.027|−0.084|−0.104|−0.029|
|V11-V13|IC 7d TP50 / SL2x / TP+SL|−0.012 / +0.022 / −0.003|−0.034 / −0.050 / −0.028|<0|–|
|V14-V16|IC 28d TP50 / SL2x / TP+SL|−0.017 / −0.001 / −0.008|−0.079 / −0.054 / −0.042|<0|–|
|V17-V18|PCS 28d TP50 / TP+SL|−0.017 / −0.005|−0.029 / −0.017|<0|–|
|V19|IC 7d F1 (IV−RV>5)|+0.032 (80/74)|−0.088|−0.117|−0.050|
|V20|IC 28d F1|−0.015|−0.138|−0.150|−0.100|
|V21|IC 7d F2|+0.131 (96/25)|+0.016 (80/78)|−0.015|+0.074|
|V22|IC 28d F2|+0.117 (96/61)|+0.021 (80/76)|+0.008|+0.124|
|V23/V24|regime switch 7d / 28d|+0.003 / −0.002|−0.031 / −0.048|<0|−0.023 / −0.055|
|V25/V26|CCS bear-only 7d / 28d|+0.019 / −0.009|−0.024 / −0.109|<0|+0.018 / −0.056|
|V27/V28|PCS bull-only 7d / 28d|−0.049 / −0.015|−0.023 / −0.018|<0|−0.042 / −0.072|
|V29/V30|switch + F1 7d / 28d|+0.009 / +0.018|−0.047 / −0.072|<0|<0|
|V31-V34|PCS / CCS with F1, 7d and 28d|+0.013 / +0.018 / +0.035 / −0.020|−0.033 / −0.060 / −0.052 / −0.080|<0|mixed, ≤ +0.009|
|V35|IC 7d F2 SL2x|=V21|+0.015|−0.029|–|
|**V36**|**IC .30/.10 7d F2 hold**|**+0.257 (83/38)**|**+0.060 (71/65)**|**+0.008**|**+0.118**|
|V37|V36 + SL2x|=V36|+0.057|+0.003|–|
|V38|IC 28d F2 SL2x|=V22|+0.022|+0.006|–|

In design SL2x never fired on F2 entries, so V35/V37/V38 equal their hold versions; ties went to the hold rule.

## Regime cells, validation (label of the day before entry)

| Version | bear | bull | mixed |
|---|---|---|---|
| V03 | −0.005 | −0.080 | −0.071 |
| V08 | +0.002 | −0.066 | −0.086 |
| V36 | +0.176 (42 trades) | +0.052 (101) | −0.110 (24) |

V36 in design: bear +0.242 (33), bull +0.309 (10), mixed +0.248 (4).

## Pass rule per finalist

| Check | V36 | V21 | V22 |
|---|---|---|---|
| Design n / days | 47/34 ✓ | 47/34 ✓ | 47/34 ✓ |
| Design mean R, bootstrap p5 | +0.257, +0.185 ✓ | +0.131, +0.115 ✓ | +0.117, +0.093 ✓ |
| Design PF, 2x costs | 7.93, +0.207 ✓ | 68.3, +0.104 ✓ | 14.3, +0.108 ✓ |
| Design random-control percentile; beats parent | 100 ✓; ✓ | 100 ✓; ✓ | 100 ✓; ✓ |
| Validation n / days | 167/108 ✓ | 167/108 ✓ | 161/105 ✓ |
| Validation mean R, PF | +0.060, 1.34 ✓ | +0.016, 1.16 ✓ | +0.021, 1.20 ✓ |
| Validation 2x costs | +0.008 ✓ | −0.015 ✗ | +0.008 ✓ |
| Without best 10 weeks | +0.015 ✓ | −0.004 ✗ | 0.000 ✗ |
| Each coin | BTC +0.076, ETH +0.047 ✓ | +0.029, +0.005 ✓ | BTC +0.060, ETH −0.008 ✗ |
| Random-control percentile | 100 ✓ | 100 ✓ | 100 ✓ |
| Episodes positive | 5/6 ✓ | 5/6 ✓ | 4/5 ✓ |
| Engine P > 0 | +0.118 ✓ | +0.074 ✓ | +0.125 ✓ |
| **Verdict** | **PASS** | FAIL | FAIL |

## V36, exact rule
Code: `sim.py::trade_m(coin, t0, "IC", 0.30, 0.10, 7, "hold")` with F2 in `run.py::select` (the DSL cannot express
options).
1. Every Friday 08:00 UTC, BTC and ETH separately, read DVOL: the hourly close at 08:00.
2. Trade only if DVOL ≥ the median of its 08:00 values over the previous 365 days (at least 90 days of history).
3. Sell the 0.30Δ put and 0.30Δ call; buy the 0.10Δ put and 0.10Δ call, strictly further out of the money.
4. Expiry the next Friday 08:00; hold to expiry, settle at the delivery price.
5. Size: 0.25% of equity / 1R.

Validation detail: 42.7 trades a year; F2 on for 41% of coin-Fridays (no trade January to late October 2023); average
win +0.33R, average loss −0.61R; 2x spread +0.032R; with the combo fee discount +0.072R; planned reward:risk 0.39.
Max drawdown 1.0% at 0.25% risk, 3.9% at 1%; worst 3 months −2.94R; 17 trades lost the full 1R. A model credit 15% too
rich would take validation to zero (haircut0 67% design, 15% validation). Prints-priced check 2024-11..2026-12:
+0.118R on 86 trades, +0.069R at 2x costs.

By year: 2021 +0.256, 2022 +0.257, 2023 +0.110, 2024 +0.009, 2025 +0.044, 2026 +0.188.

| Bear episode | Mean R | Trades |
|---|---|---|
| 2021-06..08 | +0.201 | 9 |
| 2022 | +0.257 | 24 |
| 2024-08..10 | +0.065 | 11 |
| 2025-11..2026-08 | +0.242 | 29 |
| 2026-12-04..11 | +0.010 | 2 |

Worst losses (−1R) include ETH 2024-05-17, ETH 2025-05-02, BTC 2025-02-28.
Sensitivity (validation): regime-dependent k +0.056; model IV −5% +0.033, +5% +0.075; F2 cut at the 40th percentile
+0.017, at the 60th +0.090 (monotone). The design result is inflated by selection (best of 38): believe validation.

## Variance premium check
Share of days DVOL at 08:00 was above the realised vol of the next 30 fixings (mean gap, vol points): BTC 72.0%, +8.5
(2026: 64.1%, +1.8); ETH 66.1%, +5.8 (2025: 49.6%, −3.4). The lead's 2026 figure (57%, negative gap) used Binance
closes; this uses Deribit 08:00 fixings.

## Paper route
V36 qualifies as an unpassed forward test at 0.25% risk. The paper broker has no option position yet (`PAPER_SPEC.md`
lists what it needs). The validation mean (+0.060R) is below the +0.15R promotion bar, so "not promoted" is the likely
ending unless the bear-cell edge holds. F2 is on today for both coins.

## Not tested
Real prices before 2024-11-21; real fills against the quoted book (the paper spec logs bid and ask); margin,
collateral and the inverse coin exposure; intraday stops; 2018-2020 (no DVOL); Bybit and OKX options.

## Bugs and faults
Deribit option prints start 2024-11-21; Tardis transfer cap; own faults fixed and logged (PREREG D2 engine-P 28d
window measured from mid-hour; D3 skip counter across workers); DVOL stamp trap: `challengers.dvol` stamps candle
OPEN, this study's cache stamps CLOSE. Deribit lists Fridays only about 3 weeks ahead, so live "28d" is 21d or
month-end.
