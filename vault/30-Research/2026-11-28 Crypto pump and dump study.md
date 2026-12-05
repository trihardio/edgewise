---
type: research
status: draft
market: crypto
tags: [research, crypto, pump-and-dump, momentum, mean-reversion, event-study, funding, perps]
source: claude
updated: 2026-11-28
---
# Crypto pump and dump study (2026-11-28)

Rassam asked: "develop the pump and dump bot, see which coins are high volatility, moves fast, and use that as an
advantage for profits. remember you can go long or short." Evidence first: before any strategy, an event study on
every Binance USDT-M perpetual asks whether a fast pump (or dump) is followed by a move you can take, long or short,
after real costs and real funding. Script: `scripts/research/crypto_pump_study.py` (rules in its docstring, fixed
before any result was seen). Live use: `pumps.crypto_movers` ([[Crypto]] Screener popup) and the Pump Reviewer bot.

## Verdict
**Null result under the rules fixed in advance.** 2 of 27 cells held in sample, both the short fade at the next open
held 24 h. Neither held out of sample. No long or short rule from this study counts as an edge. Net returns per trade
after costs and real funding, bootstrap 95% intervals in brackets:

| Cell | In sample | Out of sample |
|---|---|---|
| PUMP24, short at once, 24 h | +1.37% (+0.03 to +2.72), n 1,469; minus control +1.77 (+0.41 to +3.15) | +0.69% (-0.77 to +2.13), n 1,200; minus control +1.64 (+0.13 to +3.15) |
| SPIKE1, short at once, 24 h | +1.47% (+0.50 to +2.42), n 2,110; minus control +1.94 (+0.92 to +2.95) | +0.18% (-1.20 to +1.52), n 1,429; minus control +1.20 (-0.19 to +2.55) |

What the numbers describe (not an edge, and not used to pick anything):
- **Riding a pump loses.** Long continuation at 4 h and 24 h was negative in all 8 pump cells, in and out of sample
  (-0.5% to -1.8%), median -2% to -7%, 58-68% losers. At 72 h it was -0.8% to +1.1%, intervals across 0.
  Chasing a coin already up 30% in a day, or 10% in an hour, has not paid.
- **The fade leans the right way but is not clean.** Shorting at once was positive at 24 h and 72 h in all 8 pump
  cells (+0.2% to +2.9%), median +5% to +10%, 63-69% winners, ahead of the control by 0.6 to 3.1 points. Only 4 of
  the 8 cleared the bar: the 24 h cells in sample, the 72 h cells out of sample (PUMP24 +2.87%, +0.85 to +4.83;
  SPIKE1 +1.87%, +0.20 to +3.53). Choosing the 72 h hold now would be choosing on out-of-sample data, so it is not done.
- **Squeezes are the cost of the fade.** The worst 10% of fades went 41-89% against within the hold. A pumped coin
  shorted without a stop can wipe the position.
- **Funding is large after a pump and runs against the short:** -0.75% to -1.1% over 24 h and -1.3% to -1.9% over
  72 h on average (shorts pay longs). It took a third to a half of the fade's gross move.
- **Waiting for exhaustion made the fade worse.** Shorting after the first close under the pump bar's low (S1) gave
  -0.3% to -1.2% in sample. The drop starts at once.
- **Dumps:** neither side held. The 72 h rebound after a fast dump averaged +8.0% in sample (median +4.8%) and +1.1%
  out of sample (median -3.2%), both intervals across 0: a few huge rebounds carry the mean.

**What it means for the app.** `pumps.crypto_movers` sets a stage (early, extended, dumping, quiet) but no bias: the
bias stays null until a rule holds in and out of sample. The Pump Reviewer's default call is stand aside, and any call
it makes against that has to name a catalyst. No long strategy was built. One short strategy, [[Crypto Pump Fade]],
tests whether a stop above the pump's high cuts the squeeze tail that ruins the fade's average (designed from the
in-sample numbers only). Its batch result is under Strategy test below.

## Data
- **Universe:** every Binance USDT-M contract with `contractType` PERPETUAL and quote USDT whose status is TRADING
  (522) or SETTLING (121, delisted inside the window but still in `exchangeInfo`), 643 in all, from
  `https://fapi.binance.com/fapi/v1/exchangeInfo` on 2026-11-27. TradFi perps (stocks, metals) left out.
- **Survivorship:** a perp delisted and dropped from `exchangeInfo` is missing. Keeping the 121 SETTLING ones removes
  part of the bias, not all; what is left favours survivors (coins that did not die), which flatters longs.
- **Bars:** 1 h klines (`/fapi/v1/klines`), 2024-11-19 to 2026-11-27 00:00 UTC, closed bars only. A delisted perp
  prints flat zero-volume bars after delivery; every zero-volume bar is treated as missing, and no event or trade
  crosses a missing bar. Funding: every settlement from `/fapi/v1/fundingRate` (8 h, 4 h or 1 h intervals as Binance
  set them).
- **Fetch:** public REST, no key, two to three requests at a time, under 1,500 of Binance's 2,400 weight a minute.

## Definitions (fixed before any result)
Per coin and closed 1 h bar t, with qv = the bar's quote volume in USDT:

| Name | Rule |
|---|---|
| r1, r24 | close[t] / close[t-1] - 1 · close[t] / close[t-24] - 1 |
| rvol1 | qv[t] / mean(qv[t-23..t]), the live screener's `rvol_1h` |
| rvol24 | sum(qv[t-23..t]) / (sum(qv[t-191..t-24]) / 7): the last day against the 7 days before |
| value24 | sum(qv[t-23..t]); an event needs at least $1M |
| **V1 PUMP24** | r24 >= +30% and rvol24 >= 3 (a slow pump) |
| **V2 SPIKE1** | r1 >= +10% and rvol1 >= 5 (a fast pump) |
| **V3 DROP1** | r1 <= -10% and rvol1 >= 5 (a fast dump, the mirror) |
| Cooldown | after an event, no new event of that variant on that coin for 72 bars |

**Entries** at the open of the bar after the decision bar; held 4, 24 or 72 bars, out at the close.
Pumps (V1, V2): **L0** long continuation · **S0** short fade at once · **S1** short fade after exhaustion: the first
bar within 24 that closes under the event bar's low, short at the next open. Dump (V3): **S0** short continuation ·
**L0** long rebound at once · **L1** long rebound after recovery: the first close above the event bar's high within 24.

**Costs** per side: taker 0.05% plus slippage 0.10%, or 1.00% when the coin traded under $5M in the 24 h before the
decision (round trip 0.30% or 2.10%). **Funding:** the real rate of every settlement after entry and up to exit; a
long pays it, a short receives it. A net loss is floored at -100% (a short in a squeeze can lose more on paper).

**Split:** in sample = events from 2024-11-27 to 2026-03-12 (the cut 2026-03-16 is 65% of the window, minus a 96 h
embargo so no in-sample trade reaches past it); out of sample = events from 2026-03-16 to 2026-11-27.
**Control:** per event, 5 random hours on the same coin and split, at least 72 bars from any bar meeting any
variant's raw rule, $1M+ a day, same entry rules and costs (seed 20261128).
**Interval:** bootstrap 95% (5,000 resamples of whole UTC event days, because events on one day share a market move),
for the mean and for event minus control. **Held:** at least 100 events, mean net above 0 with its interval above 0,
and the event-minus-control interval above 0. Out of sample is judged once, only for cells that held in sample.
**Looks:** 27 cells (3 variants x 3 entries x 3 horizons). Each test is one-sided at 2.5% (interval above 0), so
about 0.7 cells would pass in sample by luck alone, which is why the out-of-sample test exists.

## Every look
| # | When (UTC) | What was looked at | Result |
|---|---|---|---|
| 0 | 2026-11-27 | Mechanics only on DOGE and FTM (event counts, bar gaps, no returns); a synthetic pump checked by hand | Found the forming last bar and delisted perps' flat bars: END fixed at 2026-11-27 00:00, fetch stops at delivery, zero-volume bars = missing. No return seen |
| 1 | 2026-11-27 19:52 | In sample, all 27 cells | 2 held: PUMP24 S0 24h, SPIKE1 S0 24h |
| 2 | 2026-11-27 19:53 | Out of sample, all 27 cells printed; judged only on the 2 that held | Neither held. PUMP24 S0 72h and SPIKE1 S0 72h pass the bar out of sample but failed it in sample, so they are not picked |
| 3-5 | 2026-11-27 | [[Crypto Pump Fade]] iterations 1-3, batch in-sample figures only (a wrapper printed nothing out of sample) | +0.026R, -0.017R, +0.023R |
| 6 | 2026-11-27 | Pump Fade v3, out-of-sample look 1: 60 coins by rule | +0.194R, 136 trades, 6/6 gates (custom list: no official grade) |
| 7 | 2026-11-27 | Pump Fade v3, out-of-sample look 2: Binance top 40 | -0.038R, 41 trades, 1/6 gates, grade F |

Events: PUMP24 1,471 in sample / 1,206 out of sample, SPIKE1 2,113 / 1,441, DROP1 1,271 / 769, on 627 of the 643
coins. Thin coins (under $5M a day, 1% slippage a side): 0-1% of PUMP24 events, 6% / 14% of SPIKE1, 7% / 12% of DROP1.
Columns: mean net and its interval, median, share of winners, the control's mean, event minus control and its
interval, adverse excursion (median and the worst 10%), mean funding over the hold (negative = shorts paid longs),
share of thin-coin events. Script output, unedited:

### Look 1: in sample (2024-11-27 to 2026-03-12)
| variant | entry | h | n | coins | mean net | 95% CI | median | win | control | event-control (95% CI) | MAE p50 / p90 | funding | thin | held |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PUMP24 | L0 | 4h | 1471 | 501 | -1.11% | -1.80% to -0.40% | -2.41% | 38% | -1.08% | -0.03% (-0.73% to +0.69%) | -6.86% / -18.07% | -0.28% | 0% | no |
| PUMP24 | L0 | 24h | 1469 | 501 | -1.00% | -2.68% to +0.74% | -5.76% | 33% | -1.52% | +0.52% (-1.16% to +2.28%) | -12.85% / -27.22% | -1.10% | 0% | no |
| PUMP24 | L0 | 72h | 1463 | 500 | +1.07% | -1.86% to +4.24% | -8.16% | 34% | -2.68% | +3.75% (+0.74% to +6.94%) | -17.83% / -35.05% | -1.93% | 0% | no |
| PUMP24 | S0 | 4h | 1471 | 501 | +0.56% | -0.12% to +1.21% | +1.81% | 58% | -0.84% | +1.40% (+0.72% to +2.06%) | -5.52% / -23.64% | -0.28% | 0% | no |
| PUMP24 | S0 | 24h | 1469 | 501 | +1.37% | +0.03% to +2.72% | +5.16% | 65% | -0.40% | +1.77% (+0.41% to +3.15%) | -10.50% / -47.72% | -1.10% | 0% | yes |
| PUMP24 | S0 | 72h | 1463 | 500 | +1.36% | -0.44% to +3.11% | +7.55% | 65% | +0.79% | +0.58% (-1.34% to +2.40%) | -14.40% / -66.91% | -1.93% | 0% | no |
| PUMP24 | S1 | 4h | 874 | 392 | -0.32% | -0.87% to +0.23% | +0.05% | 51% | -0.92% | +0.60% (+0.04% to +1.16%) | -3.68% / -12.94% | -0.10% | 0% | no |
| PUMP24 | S1 | 24h | 872 | 392 | -0.76% | -2.00% to +0.43% | +1.45% | 55% | -0.51% | -0.25% (-1.53% to +0.98%) | -7.85% / -30.32% | -0.48% | 0% | no |
| PUMP24 | S1 | 72h | 868 | 392 | -0.78% | -2.54% to +1.00% | +3.19% | 58% | +0.48% | -1.26% (-3.12% to +0.65%) | -12.06% / -51.48% | -0.98% | 0% | no |
| SPIKE1 | L0 | 4h | 2113 | 519 | -0.72% | -1.39% to -0.03% | -2.58% | 38% | -1.12% | +0.40% (-0.28% to +1.10%) | -6.56% / -17.22% | -0.23% | 6% | no |
| SPIKE1 | L0 | 24h | 2110 | 519 | -1.82% | -2.89% to -0.69% | -5.88% | 32% | -1.62% | -0.20% (-1.32% to +0.95%) | -11.23% / -25.27% | -0.96% | 6% | no |
| SPIKE1 | L0 | 72h | 2104 | 519 | +0.27% | -1.70% to +2.61% | -6.98% | 33% | -2.69% | +2.97% (+0.87% to +5.37%) | -15.17% / -31.57% | -1.65% | 6% | no |
| SPIKE1 | S0 | 4h | 2113 | 519 | +0.13% | -0.44% to +0.69% | +1.69% | 58% | -0.96% | +1.09% (+0.52% to +1.66%) | -6.32% / -24.52% | -0.23% | 6% | no |
| SPIKE1 | S0 | 24h | 2110 | 519 | +1.47% | +0.50% to +2.42% | +5.02% | 66% | -0.47% | +1.94% (+0.92% to +2.95%) | -9.70% / -41.13% | -0.96% | 6% | yes |
| SPIKE1 | S0 | 72h | 2104 | 519 | +1.30% | +0.07% to +2.55% | +5.93% | 65% | +0.63% | +0.67% (-0.67% to +2.03%) | -12.56% / -57.43% | -1.65% | 6% | no |
| SPIKE1 | S1 | 4h | 604 | 318 | -0.65% | -1.37% to +0.03% | -0.17% | 48% | -1.01% | +0.36% (-0.36% to +1.05%) | -3.22% / -12.21% | -0.07% | 1% | no |
| SPIKE1 | S1 | 24h | 603 | 318 | -1.19% | -2.57% to +0.14% | +0.01% | 50% | -0.59% | -0.60% (-1.98% to +0.77%) | -7.55% / -26.84% | -0.33% | 1% | no |
| SPIKE1 | S1 | 72h | 600 | 317 | -1.17% | -3.00% to +0.68% | +0.50% | 51% | +0.35% | -1.53% (-3.45% to +0.38%) | -11.73% / -41.22% | -0.61% | 1% | no |
| DROP1 | S0 | 4h | 1271 | 523 | -0.42% | -0.99% to +0.43% | -0.62% | 46% | -0.95% | +0.53% (-0.04% to +1.38%) | -6.41% / -19.04% | -0.09% | 7% | no |
| DROP1 | S0 | 24h | 1269 | 523 | -1.69% | -3.18% to +0.81% | -1.54% | 45% | -0.52% | -1.16% (-2.69% to +1.38%) | -11.19% / -30.77% | -0.31% | 7% | no |
| DROP1 | S0 | 72h | 1262 | 522 | -7.71% | -14.49% to +1.00% | -5.65% | 39% | +0.50% | -8.22% (-15.06% to +0.59%) | -18.29% / -48.16% | -0.59% | 7% | no |
| DROP1 | L0 | 4h | 1271 | 523 | -0.44% | -1.26% to +0.14% | -0.20% | 49% | -1.13% | +0.69% (-0.15% to +1.28%) | -9.22% / -20.79% | -0.09% | 7% | no |
| DROP1 | L0 | 24h | 1269 | 523 | +1.11% | -1.51% to +2.70% | +0.52% | 52% | -1.55% | +2.66% (+0.01% to +4.28%) | -11.48% / -26.66% | -0.31% | 7% | no |
| DROP1 | L0 | 72h | 1262 | 522 | +7.95% | -0.95% to +14.72% | +4.77% | 59% | -2.58% | +10.52% (+1.63% to +17.40%) | -13.47% / -33.05% | -0.59% | 7% | no |
| DROP1 | L1 | 4h | 146 | 122 | -1.13% | -5.17% to +2.11% | -0.18% | 47% | -1.21% | +0.08% (-3.97% to +3.31%) | -4.73% / -23.65% | -0.12% | 1% | no |
| DROP1 | L1 | 24h | 146 | 122 | -3.74% | -7.48% to -0.28% | -4.05% | 32% | -1.76% | -1.98% (-5.75% to +1.52%) | -10.57% / -31.09% | -0.52% | 1% | no |
| DROP1 | L1 | 72h | 146 | 122 | -0.83% | -7.98% to +8.86% | -7.60% | 29% | -2.76% | +1.93% (-5.23% to +11.64%) | -15.17% / -35.43% | -0.80% | 1% | no |

### Look 2: out of sample (2026-03-16 to 2026-11-27)
| variant | entry | h | n | coins | mean net | 95% CI | median | win | control | event-control (95% CI) | MAE p50 / p90 | funding | thin | held |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PUMP24 | L0 | 4h | 1206 | 399 | -0.52% | -1.31% to +0.26% | -2.16% | 42% | -1.62% | +1.10% (+0.30% to +1.89%) | -7.59% / -18.66% | -0.20% | 1% | no |
| PUMP24 | L0 | 24h | 1200 | 398 | -0.49% | -2.22% to +1.24% | -6.79% | 36% | -2.06% | +1.57% (-0.21% to +3.34%) | -15.06% / -29.30% | -0.75% | 1% | no |
| PUMP24 | L0 | 72h | 1185 | 392 | -0.81% | -3.65% to +2.36% | -10.55% | 30% | -2.83% | +2.02% (-0.84% to +5.20%) | -19.98% / -37.81% | -1.26% | 1% | no |
| PUMP24 | S0 | 4h | 1206 | 399 | -0.08% | -0.87% to +0.72% | +1.55% | 56% | -1.39% | +1.30% (+0.51% to +2.12%) | -6.50% / -26.36% | -0.20% | 1% | no |
| PUMP24 | S0 | 24h | 1200 | 398 | +0.69% | -0.77% to +2.13% | +6.14% | 63% | -0.95% | +1.64% (+0.13% to +3.15%) | -12.71% / -54.43% | -0.75% | 1% | no |
| PUMP24 | S0 | 72h | 1185 | 392 | +2.87% | +0.85% to +4.83% | +9.95% | 69% | -0.19% | +3.05% (+0.98% to +5.07%) | -16.91% / -89.02% | -1.26% | 1% | yes |
| PUMP24 | S1 | 4h | 711 | 315 | +0.22% | -0.54% to +0.98% | +0.46% | 53% | -1.45% | +1.67% (+0.90% to +2.44%) | -3.99% / -14.51% | -0.07% | 0% | no |
| PUMP24 | S1 | 24h | 705 | 313 | +0.62% | -0.80% to +2.04% | +2.41% | 59% | -1.34% | +1.96% (+0.49% to +3.41%) | -8.11% / -33.77% | -0.31% | 0% | no |
| PUMP24 | S1 | 72h | 698 | 309 | +0.78% | -1.33% to +2.80% | +4.29% | 63% | -0.75% | +1.53% (-0.65% to +3.62%) | -11.82% / -58.03% | -0.59% | 0% | no |
| SPIKE1 | L0 | 4h | 1441 | 431 | -0.69% | -1.49% to +0.11% | -2.79% | 38% | -1.68% | +0.99% (+0.19% to +1.80%) | -8.00% / -18.42% | -0.21% | 14% | no |
| SPIKE1 | L0 | 24h | 1429 | 429 | -0.62% | -2.15% to +0.90% | -6.68% | 34% | -2.13% | +1.50% (-0.05% to +3.04%) | -13.23% / -27.89% | -0.86% | 14% | no |
| SPIKE1 | L0 | 72h | 1418 | 426 | -0.76% | -3.09% to +1.68% | -8.99% | 31% | -3.11% | +2.35% (-0.05% to +4.79%) | -17.41% / -35.81% | -1.43% | 14% | no |
| SPIKE1 | S0 | 4h | 1441 | 431 | -0.34% | -1.12% to +0.44% | +1.68% | 57% | -1.46% | +1.12% (+0.34% to +1.90%) | -7.01% / -27.05% | -0.21% | 14% | no |
| SPIKE1 | S0 | 24h | 1429 | 429 | +0.18% | -1.20% to +1.52% | +5.54% | 64% | -1.01% | +1.20% (-0.19% to +2.55%) | -10.92% / -53.04% | -0.86% | 14% | no |
| SPIKE1 | S0 | 72h | 1418 | 426 | +1.87% | +0.20% to +3.53% | +7.69% | 66% | -0.03% | +1.90% (+0.19% to +3.59%) | -14.88% / -83.78% | -1.43% | 14% | yes |
| SPIKE1 | S1 | 4h | 488 | 283 | -0.59% | -1.54% to +0.29% | +0.13% | 51% | -1.57% | +0.98% (+0.03% to +1.87%) | -3.16% / -13.78% | -0.08% | 1% | no |
| SPIKE1 | S1 | 24h | 484 | 283 | -0.78% | -2.08% to +0.58% | +0.71% | 54% | -1.17% | +0.39% (-0.97% to +1.78%) | -6.56% / -29.33% | -0.39% | 1% | no |
| SPIKE1 | S1 | 72h | 477 | 280 | -0.32% | -2.38% to +1.71% | +2.01% | 57% | -0.44% | +0.12% (-2.07% to +2.22%) | -9.57% / -51.49% | -0.97% | 1% | no |
| DROP1 | S0 | 4h | 769 | 309 | -0.74% | -1.89% to +0.39% | -0.04% | 50% | -1.43% | +0.69% (-0.48% to +1.81%) | -4.95% / -22.52% | -0.12% | 12% | no |
| DROP1 | S0 | 24h | 766 | 309 | -0.56% | -2.35% to +1.14% | +1.28% | 54% | -1.03% | +0.47% (-1.38% to +2.21%) | -8.81% / -40.56% | -0.44% | 12% | no |
| DROP1 | S0 | 72h | 760 | 307 | -0.02% | -2.12% to +2.02% | +2.14% | 56% | -0.35% | +0.33% (-1.85% to +2.46%) | -12.90% / -64.25% | -0.73% | 12% | no |
| DROP1 | L0 | 4h | 769 | 309 | -0.03% | -1.26% to +1.35% | -0.99% | 43% | -1.64% | +1.61% (+0.37% to +2.98%) | -5.40% / -19.93% | -0.12% | 12% | no |
| DROP1 | L0 | 24h | 766 | 309 | -0.13% | -1.98% to +1.80% | -2.64% | 42% | -2.03% | +1.90% (+0.07% to +3.83%) | -10.02% / -29.09% | -0.44% | 12% | no |
| DROP1 | L0 | 72h | 760 | 307 | +1.08% | -1.94% to +4.77% | -3.22% | 40% | -2.72% | +3.80% (+0.78% to +7.52%) | -13.08% / -37.93% | -0.73% | 12% | no |
| DROP1 | L1 | 4h | 120 | 91 | -0.91% | -3.96% to +1.95% | -1.11% | 46% | -1.80% | +0.89% (-2.15% to +3.74%) | -6.88% / -24.85% | -0.17% | 0% | no |
| DROP1 | L1 | 24h | 120 | 91 | -0.97% | -5.37% to +3.88% | -2.88% | 42% | -2.32% | +1.35% (-3.06% to +6.24%) | -12.63% / -39.75% | -0.70% | 0% | no |
| DROP1 | L1 | 72h | 117 | 88 | +1.45% | -8.32% to +13.83% | -5.17% | 33% | -3.00% | +4.45% (-5.38% to +16.89%) | -15.74% / -48.44% | -0.78% | 0% | no |

## Strategy test
[[Crypto Pump Fade]] (short only, 1 h, `strategies/crypto-pump-fade.yaml`) took the in-sample fade and added a stop
above the pump's high, a 2R target, a 24-bar time stop and 3 of 5 exhaustion confluences. Graded with the pooled
crypto batch on Binance spot bars (costs: 0.1% taker and 10 bps a side, flat 0.01% funding per 8 h):

| Universe | OOS trades | Exp R | PF | Max DD | Demo ($10k) | Avg win | Grade |
|---|---|---|---|---|---|---|---|
| 60 coins with the most in-sample events and a spot pair today | 136 | +0.194 | 1.49 | -8.5% | +31.4% | +14.0% | B by the grade code, not official (custom list) |
| Binance top 40 today | 41 | -0.038 | 0.92 | -5.9% | -0.8% | +10.6% | **F** (official) |

The 60-coin result rests on its out-of-sample half (+0.19R vs +0.02R in sample), on five coins (69% of the R), and on
the batch's flat funding: real funding after pumps was about -0.75% per 24 h against the short, about 0.06R a trade
at these stops. Not an edge.

## Caveats
- **Survivorship:** perps delisted and dropped from `exchangeInfo` are missing; the 121 delisted ones still listed
  are in. The batch coins need a Binance spot pair today.
- **Fills:** entries and exits at bar opens and closes with a flat slippage; a real pump trades in seconds and the
  spread can be far wider than 10 bps. The 1% thin-coin slippage is a guess, not measured.
- **Shorts:** borrowing or a perp short may be unavailable or capped on a pumping coin; a squeeze can liquidate a
  leveraged short before the 72 h mark. Net returns were floored at -100%.
- **Independence:** events cluster (many coins pump on the same day); the day-level bootstrap allows for that, but
  coins move together across days too, so the intervals are a floor on the true uncertainty.
- **Looks:** 27 cells were judged in sample; luck alone gives about 0.7 passes. The 2 that passed are one trade (short
  at once, 24 h) on two overlapping pump definitions, so they are close to one finding, and it failed out of sample.
- **Regime:** both halves cover one market cycle (late 2024 to late 2026); the second half suited fades better.

