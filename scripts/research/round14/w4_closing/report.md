# Round 14 W4: IDX closing-auction markdown. Report (2026-12-11)

## 1. Verdict
**Nothing passes. No finalist was named, so the validation window (2022-07-01..2023-01-06) was never read and is still clean.**
18 versions were pre-registered and run on the design window (entries 2021-11-01..2022-06-30). Every one fails at least one design gate; none passes the paper-route rule.
- The closing markdown is a real selection effect. A random close entry with the same stops loses 0.25 to 0.75R; buying a markdown of 2.5% or more loses far less, and the best versions are positive (A_X25_D3 +0.248R, A_X25_D1 +0.185R, PF 1.46 and 1.35, win 58.8% against a break-even of 49.5% and 51.4%). Both beat both controls.
- It is too small to trade. The best version nets +0.53% a trade (gross +0.93%), against the 3% target. Its day-clustered 5th percentile is -0.032R (68 trades on 34 days), and it is negative at 2x costs under both definitions of 2x (-0.50R mine, -0.12R round-13 style).
- Bigger markdown is better: X 1.5% / 2.0% / 2.5% give -0.32 / +0.04 / +0.19R on the same exit (entry A, exit D1). At 3% and more there are only 63 events in 14 months (44 design, 19 validation): too few to pass the 30-trade gate in validation.
- **The fill question decides it.** The reversal is not captured at the next open. Entry C (buy the next opening auction) loses -0.76 to -1.41R, and the open already closes only a fifth to a third of the gap on median (design, descriptive, Table 4). If a post-closing or auction buy cannot be had, there is nothing left to trade.
- Regime: the whole design window is labelled bull. This test says nothing about the bear regime the market is in now (the one bear stretch in the data, 2022-12-07..2023-01-06, sits in the unread validation window).

## 2. Can the order fill? (Task 1)
| | Window 2021-11-01..2023-01-06 (pandemic hours, until 2023-04-02) | Today (read 2026-12-11) |
|---|---|---|
| Continuous session 2 | 13:30:00-14:49:59, Mon-Fri | 13:30-15:49:59 Mon-Thu, 14:00-15:49:59 Fri |
| Pre-closing (orders in, then one call) | 14:50:00-15:00:59; from 2021-12-06 the close is at a random time in 14:58-15:00, with indicative price and volume shown | input 15:50:00-15:59:59, random closing from 15:58, no-withdraw 15:56-15:59:59, matching 16:00:00-16:01:59 |
| Post-closing | 15:01:00-15:15:00 | 16:02:00-16:15:00 |
| Price of a post-closing buy | the closing price only | the closing price only |

Sources: window hours, Kontan, article on the 3 April 2023 hours change, "before" column: https://investasi.kontan.co.id/news/jam-perdagangan-bei-balik-normal-3-april-simak-rinciannya;
random closing and indicative price/volume from 2021-12-06: https://mediaasuransinews.co.id/news-in-brief/bei-resmi-luncurkan-4-fitur-baru-sistem-perdagangan-bursa/ (2021-12-07);
today and the matching rules: IDX, https://www.idx.id/en/products-services/trading-hours-and-mechanism/ (undated page, read 2026-12-11; `config/markets.yaml` idx.sessions agrees).
The minute bars agree with all three: last continuous minute 14:49 on 91% of liquid stock-days, a closing print on 98.4-99.9% of them (in the 15:00 bar itself on 95.8% in 2022, 99.0% in 2021), post-closing minutes to 15:14 (`sanity.json`). Live Yahoo 1-minute BBRI on 2026-12-10 shows the same shape one hour later (continuous to 15:49, a 13.8M-share 16:00 bar, post-closing minutes 16:02-16:14 at the same price).
ARB is 7% for every price, before and after the 2023-04-03 hours change (https://emitennews.com/news/batasan-arb-tetap-normalisasi-jam-perdagangan-bursa-efektif-3-april-2023); `config/markets.yaml` still lists 7% today.

**Answer.**
- The pre-closing call matches by price and time priority at one closing price, so a buy limit strictly above the print should be matched at the print. IDX publishes no guarantee of the quantity.
- The post-closing session matches continuously, by time priority, and IDX says matching can be "fully or partially". A buy there gets exactly the closing price, but only what sellers who arrive at that price supply, behind everyone already in the queue. It cannot be assumed to fill.
- So three fill models were run, none assumed: **A** resting limit in the call, filled at the print, full order only if it is at most 10% of the auction's value; **B** buy at the print in the post-closing session, full order only if it is at most 10% of the post-closing value traded; **C** the next day's opening auction (+1 tick), with the closing fill not assumed at all.
- Order value = min(0.25% of Rp 100m / stop distance, 20% of Rp 100m), median about Rp 20m. Fill rate (orders that fit): A 84-95%, B 72-84%, C 100%.
- Not verifiable here: whether a retail broker accepts a pre-closing limit order for a stock that is already marked down, and the queue position in the post-closing session. The bars show volume at the print after the auction on 97-99% of stock-days, but not who got it.

## 3. What ran
- Prereg `PREREG.md` (sha256 ded49313... recorded in `prereg.v1.sha256` before any new result; one text-only edit afterwards, see deviations; `prereg.v2.sha256`). 18 versions, closed list, 3 finalists at most. Counts of events and gate shares were read before the prereg (no returns); the parent's m=1..3 design numbers were known.
- **Reconciliation.** My pipeline (own day table, universe, exit simulator) replicates round 13's F2 rule on design entries: 2,010 and 411 trades, identical R to 1e-9, 0 trades missing either way (`reconcile.json`; round 13's validation rows were never read). Three A_X25_D1 trades were also checked by hand against the raw minute rows (target, stop and time exit, fees and tick included): all three agree.
- Versions: entry A (auction limit) x X in {1.5, 2.0, 2.5}% x exit D1..D4 (12); entry B (post-closing at the print) x X, D1 (3); entry C (next open) x X, D1 (3). D1 target = last continuous price L, stop = half the gap below the fill (planned 2R), exit end of next morning session; D2 target L + gap/2; D3 same as D1 but hold to 14:49 next day; D4 stop = full gap (planned 1R).
- Costs: fees 0.15% / 0.25% (`config/markets.yaml`), one tick on stops, time exits and entry C, none on a resting limit; "2x" in the prereg = fees doubled, every slipped fill 2 ticks and one tick on the limit fills too. Because that is harsher than round 13's 2x (a resting limit stays free), both are reported.
- Controls: stricter than round 13 (a control does not pay the extra tick round 13's did): same symbol on a random day of the same regime label and another month, and same day on a random other symbol; 200 draws each; the version must beat the 95th percentile of both.
- Gates (design): trades >= 30 and event days >= 20, mean R > 0 with day-clustered bootstrap p05 > 0, PF >= 1.2, positive at 2x, beats both controls.

## 4. Results, design window (entries 2021-11-01..2022-06-30)
### Table 1: every version, design period (strict set: the full order fits the volume gate; entry C is not gated)

| Version | Trades | Per year | Fill rate | Win % | Break-even % | Mean R | p05 | PF | Net % | Gross % | Share >= +3% | Planned R:R | Demo DD 1% risk | Time exits locked |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A_X15_D1 | 286 | 429 | 84% | 48.3% | 57.8% | -0.318 | -0.536 | 0.68 | -0.26 | +0.14 | 2.8% | 1.83 | 16% | 0 |
| A_X15_D2 | 286 | 429 | 84% | 41.6% | 49.9% | -0.315 | -0.559 | 0.72 | -0.33 | +0.07 | 10.1% | 2.84 | 19% | 0 |
| A_X15_D3 | 286 | 429 | 84% | 47.9% | 56.7% | -0.303 | -0.519 | 0.70 | -0.24 | +0.16 | 3.8% | 1.83 | 16% | 0 |
| A_X15_D4 | 297 | 446 | 87% | 52.9% | 61.7% | -0.182 | -0.306 | 0.70 | -0.28 | +0.12 | 3.4% | 1.00 | 16% | 0 |
| A_X20_D1 | 119 | 178 | 86% | 55.5% | 53.9% | +0.043 | -0.167 | 1.06 | +0.15 | +0.55 | 5.9% | 1.84 | 4% | 0 |
| A_X20_D2 | 119 | 178 | 86% | 50.4% | 49.1% | +0.040 | -0.203 | 1.05 | +0.01 | +0.41 | 23.5% | 2.84 | 5% | 0 |
| A_X20_D3 | 119 | 178 | 86% | 53.8% | 51.9% | +0.057 | -0.169 | 1.08 | +0.19 | +0.59 | 8.4% | 1.84 | 5% | 0 |
| A_X20_D4 | 125 | 188 | 91% | 58.4% | 57.1% | +0.022 | -0.115 | 1.05 | +0.12 | +0.52 | 6.4% | 1.00 | 5% | 0 |
| A_X25_D1 | 68 | 102 | 91% | 58.8% | 51.4% | +0.185 | -0.055 | 1.35 | +0.41 | +0.81 | 8.8% | 1.86 | 3% | 0 |
| A_X25_D2 | 68 | 102 | 91% | 51.5% | 50.8% | +0.016 | -0.256 | 1.03 | -0.04 | +0.36 | 19.1% | 2.87 | 5% | 0 |
| A_X25_D3 | 68 | 102 | 91% | 58.8% | 49.5% | +0.248 | -0.032 | 1.46 | +0.53 | +0.93 | 13.2% | 1.86 | 3% | 0 |
| A_X25_D4 | 71 | 106 | 95% | 59.2% | 54.5% | +0.069 | -0.084 | 1.21 | +0.26 | +0.66 | 9.9% | 1.00 | 2% | 0 |
| B_X15_D1 | 245 | 368 | 72% | 44.1% | 57.7% | -0.456 | -0.686 | 0.58 | -0.42 | -0.02 | 3.3% | 1.83 | 20% | 0 |
| B_X20_D1 | 103 | 154 | 75% | 53.4% | 54.2% | -0.024 | -0.266 | 0.97 | +0.01 | +0.41 | 6.8% | 1.83 | 6% | 0 |
| B_X25_D1 | 63 | 94 | 84% | 54.0% | 51.9% | +0.054 | -0.212 | 1.09 | +0.14 | +0.54 | 9.5% | 1.87 | 3% | 0 |
| C_X15_D1 | 202 | 303 | 100% | 16.3% | 61.1% | -1.412 | -1.570 | 0.12 | -1.38 | -0.98 | 2.5% | 1.73 | 43% | 1 |
| C_X20_D1 | 92 | 138 | 100% | 20.7% | 55.8% | -0.978 | -1.169 | 0.21 | -1.29 | -0.89 | 2.2% | 1.82 | 21% | 1 |
| C_X25_D1 | 54 | 81 | 100% | 24.1% | 54.7% | -0.763 | -0.984 | 0.26 | -1.14 | -0.74 | 3.7% | 1.82 | 12% | 1 |

### Table 2: costs, controls and robustness, design period

| Version | Mean R at 2x (this prereg) | Mean R at 2x (round-13 style) | PF at 2x | Net % at 2x | Mean R w/o best 5% symbols | All signals (ungated) mean R, n | Control (a) mean / p95 | Control (b) mean / p95 | Gates failed |
|---|---|---|---|---|---|---|---|---|---|
| A_X15_D1 | -1.652 | -0.954 | 0.09 | -1.73 | -0.478 | -0.358, 342 | -0.704 / -0.554 | -0.747 / -0.606 | meanR>0, p05>0, pf>=1.2, 2x>0 |
| A_X15_D2 | -1.650 | -1.001 | 0.16 | -1.80 | -0.533 | -0.358, 342 | -0.726 / -0.580 | -0.767 / -0.618 | meanR>0, p05>0, pf>=1.2, 2x>0 |
| A_X15_D3 | -1.636 | -0.927 | 0.10 | -1.71 | -0.476 | -0.349, 342 | -0.706 / -0.545 | -0.766 / -0.601 | meanR>0, p05>0, pf>=1.2, 2x>0 |
| A_X15_D4 | -0.914 | -0.519 | 0.10 | -1.76 | -0.279 | -0.182, 342 | -0.448 / -0.341 | -0.463 / -0.364 | meanR>0, p05>0, pf>=1.2, 2x>0 |
| A_X20_D1 | -0.828 | -0.405 | 0.28 | -1.20 | -0.122 | -0.017, 138 | -0.545 / -0.343 | -0.599 / -0.412 | p05>0, pf>=1.2, 2x>0 |
| A_X20_D2 | -0.831 | -0.441 | 0.35 | -1.34 | -0.194 | +0.005, 138 | -0.560 / -0.348 | -0.615 / -0.372 | p05>0, pf>=1.2, 2x>0 |
| A_X20_D3 | -0.814 | -0.376 | 0.30 | -1.16 | -0.100 | -0.013, 138 | -0.551 / -0.343 | -0.615 / -0.424 | p05>0, pf>=1.2, 2x>0 |
| A_X20_D4 | -0.470 | -0.218 | 0.27 | -1.25 | -0.074 | -0.007, 138 | -0.347 / -0.221 | -0.359 / -0.224 | p05>0, pf>=1.2, 2x>0 |
| A_X25_D1 | -0.560 | -0.201 | 0.38 | -0.97 | +0.046 | +0.083, 75 | -0.462 / -0.221 | -0.515 / -0.297 | p05>0, 2x>0 |
| A_X25_D2 | -0.729 | -0.417 | 0.34 | -1.41 | -0.189 | -0.064, 75 | -0.448 / -0.171 | -0.537 / -0.277 | p05>0, pf>=1.2, 2x>0 |
| A_X25_D3 | -0.498 | -0.116 | 0.44 | -0.85 | +0.106 | +0.131, 75 | -0.467 / -0.218 | -0.535 / -0.319 | p05>0, 2x>0 |
| A_X25_D4 | -0.341 | -0.135 | 0.35 | -1.14 | +0.001 | +0.017, 75 | -0.260 / -0.099 | -0.310 / -0.172 | p05>0, 2x>0 |
| B_X15_D1 | -1.801 | -1.117 | 0.09 | -1.91 | -0.640 | -0.358, 342 | -0.676 / -0.513 | -0.749 / -0.611 | meanR>0, p05>0, pf>=1.2, 2x>0 |
| B_X20_D1 | -0.889 | -0.468 | 0.26 | -1.37 | -0.211 | -0.017, 138 | -0.528 / -0.301 | -0.597 / -0.395 | meanR>0, p05>0, pf>=1.2, 2x>0 |
| B_X25_D1 | -0.701 | -0.341 | 0.32 | -1.26 | -0.121 | +0.083, 75 | -0.445 / -0.174 | -0.526 / -0.296 | p05>0, pf>=1.2, 2x>0 |
| C_X15_D1 | -2.896 | -2.851 | 0.02 | -2.84 | -1.499 | -1.412, 202 | -1.290 / -1.183 | -1.258 / -1.162 | meanR>0, p05>0, pf>=1.2, 2x>0, beats_a, beats_b |
| C_X20_D1 | -2.036 | -1.987 | 0.03 | -2.64 | -1.099 | -0.978, 92 | -1.031 / -0.871 | -1.058 / -0.904 | meanR>0, p05>0, pf>=1.2, 2x>0, beats_a, beats_b |
| C_X25_D1 | -1.622 | -1.579 | 0.06 | -2.48 | -0.864 | -0.763, 54 | -0.879 / -0.684 | -0.897 / -0.684 | meanR>0, p05>0, pf>=1.2, 2x>0, beats_a, beats_b |

### Table 3: by year and by regime label of the signal day (strict set, mean R and trades; design period only)

| Version | 2021 (Nov-Dec) | 2022 (Jan-Jun) | bull | mixed | bear |
|---|---|---|---|---|---|
| A_X15_D1 | -0.21 (72) | -0.35 (214) | -0.32 (286) | none | none |
| A_X15_D2 | -0.03 (72) | -0.41 (214) | -0.32 (286) | none | none |
| A_X15_D3 | -0.13 (72) | -0.36 (214) | -0.30 (286) | none | none |
| A_X15_D4 | -0.17 (73) | -0.19 (224) | -0.18 (297) | none | none |
| A_X20_D1 | +0.09 (37) | +0.02 (82) | +0.04 (119) | none | none |
| A_X20_D2 | +0.17 (37) | -0.02 (82) | +0.04 (119) | none | none |
| A_X20_D3 | +0.16 (37) | +0.01 (82) | +0.06 (119) | none | none |
| A_X20_D4 | +0.09 (38) | -0.01 (87) | +0.02 (125) | none | none |
| A_X25_D1 | +0.09 (20) | +0.23 (48) | +0.19 (68) | none | none |
| A_X25_D2 | +0.16 (20) | -0.04 (48) | +0.02 (68) | none | none |
| A_X25_D3 | +0.28 (20) | +0.23 (48) | +0.25 (68) | none | none |
| A_X25_D4 | -0.05 (21) | +0.12 (50) | +0.07 (71) | none | none |
| B_X15_D1 | -0.42 (69) | -0.47 (176) | -0.46 (245) | none | none |
| B_X20_D1 | +0.12 (35) | -0.10 (68) | -0.02 (103) | none | none |
| B_X25_D1 | -0.05 (22) | +0.11 (41) | +0.05 (63) | none | none |
| C_X15_D1 | -1.44 (57) | -1.40 (145) | -1.41 (202) | none | none |
| C_X20_D1 | -0.97 (29) | -0.98 (63) | -0.98 (92) | none | none |
| C_X25_D1 | -0.79 (18) | -0.75 (36) | -0.76 (54) | none | none |

Design-period U-days with a markdown of at least 1.5% to a print that is not in the 15:00 bar (dropped, no auction bar): 5 of 358.

### Table 4: where the reversal happens, exploratory, design window only (not a version, no finalist can come from it; `explore_gap.py`)
Buy at the print, all liquid stock-days (U) with a print, by markdown size. "Net" = after fees and a tick on the sale, no stop and no target.
| Markdown | Days with it | Stock-days | Print to next open, mean % | Median share of the gap closed at the open | Open at or above L | Net sell at open, mean % | Net sell at 11:29 next day, mean % |
|---|---|---|---|---|---|---|---|
| < 0.5% | 144 | 11,464 | +0.03 | n/a | 70% | -0.85 | -1.00 |
| 0.5-1% | 144 | 2,758 | +0.33 | 50% | 48% | -0.65 | -0.70 |
| 1-1.5% | 141 | 507 | +0.40 | 33% | 25% | -0.48 | -0.23 |
| 1.5-2% | 105 | 204 | +0.33 | 25% | 13% | -0.68 | -0.69 |
| 2-2.5% | 48 | 63 | +0.42 | 20% | 14% | -0.47 | +0.26 |
| >= 2.5% | 37 | 75 | +0.64 | 17% | 1% | -0.27 | +0.15 |
Selling at the open never pays; holding to the end of the next morning is about +0.2% a trade at markdowns of 2% and more (138 stock-days). The opening gap recovers a fifth of the markdown or less; the rest of the reversal, where there is one, comes during the morning.
Entry C check (`check_c.py`): starting the stop at minute 1 instead of minute 0 changes C's mean R by 0.03 or less, so the open-minute stop is not what sinks it. Open to end of session 1 is +0.24 / +0.45 / +0.38% on average for X 1.5 / 2.0 / 2.5, below the roughly 0.4% fees plus a tick, and the tight stop (half the remaining gap) is hit on 59-78% of C trades.

## 5. Finalists and the paper-route verdict
**None. No version passed the design gates, so no finalist file lists a version (`finalists.json` is empty, sha256 in `looks.json`), validation looks taken: 0.** Versions tried: 18.
Closest (design only, so a flattering selection of 18):
| Version | Trades / days | Mean R [p05] | PF | Net % | Gates failed |
|---|---|---|---|---|---|
| A_X25_D3 | 68 / 34 | +0.248 [-0.032] | 1.46 | +0.53 | p05 > 0, positive at 2x (-0.50; round-13 style -0.12) |
| A_X25_D1 | 68 / 34 | +0.185 [-0.055] | 1.35 | +0.41 | p05 > 0, positive at 2x (-0.56; -0.20) |
| A_X25_D4 | 71 / 36 | +0.069 [-0.084] | 1.21 | +0.26 | p05 > 0, 2x |
| A_X20_D3 | 119 / 61 | +0.057 [-0.169] | 1.08 | +0.19 | p05 > 0, PF >= 1.2, 2x |
Their rule, for the record, if the lead wants it on paper regardless of the gates (it does not meet the rule, so I do not recommend it): at 14:50 note the last continuous price L of a liquid stock (20-session mean value of Rp 10 bn or more); place a pre-closing buy limit at floor_tick(0.975 L) + 1 tick; if it fills at the print P, sell limit at L (planned 2R), stop at P - (L - P)/2, time exit at the last continuous minute of the next day. About 100 trades a year at 90% fill, +0.5% net a trade at best.
The paper-route rule needs a design pass first; none exists, so nothing goes to forward testing from this workstream.

## 6. Not tested, and why
- **The validation window.** Untouched by rule. It holds 46 events at X >= 2.5% and 108 at X >= 2.0% (counts only), and the only bear sessions of the window (2022-12-07 on). A later round may spend it once, on a version named in advance.
- **X of 3% and more**: 63 events in 14 months, 19 in validation: cannot reach 30 trades or 20 event days there.
- **Bear regime**: the design window is 100% bull-labelled; every regime table has only a bull row.
- **Third look on live Yahoo bars**: not run (no finalist). Yahoo serves 1-minute bars for 7 sessions (2026-12-03..2026-12-11) and 5-minute for 30 days; the closing structure is the same one hour later (continuous to 15:49, call at 16:00, post-closing 16:02-16:14), so the same code works with CONT_END 15:50 and CLOSE_MIN 16:00.
- **Real execution**: queue position in the post-closing session, price impact of our order on a thin call, broker acceptance of pre-closing limits, partial fills (the strict set drops orders over the 10% gates; the all-signals mean R beside it in Table 2 is lower: at X 2.5% it is +0.083R for D1, so the strict number is flattering by about 0.1R).
- **Survivorship**: the Kaggle list is the 2023 listing, so names delisted before then are missing.
- **Dividend days**: prices are not dividend-adjusted; an ex-dividend morning lowers the target's reach slightly. Not corrected.

## 7. Deviations from the prereg
1. `PREREG.md` was edited once after the first results: the "Matching rules" bullet was paraphrased to keep to the one-short-phrase limit for quotes. No rule, version, gate or number changed. Hashes: v1 `ded49313...` (copy in `work/PREREG.v1.md`), v2 `41c3b742...`.
2. Round-13-style 2x (resting limit fills stay free) is reported beside the prereg's 2x; the gate used the prereg's. No verdict depends on the choice (all versions are negative under both).
3. Exploratory descriptives (Table 4, `check_c.py`) were added after the design verdict. They are not versions and fed no selection.
4. Controls were run for every version, not only those passing the other gates.
5. Third look not run (no finalist).

## 8. Data faults and quirks found
- The prereg's line "closing print in the 15:00 bar on 98-99%" is wrong for 2022 (95.8%; a print exists on 98.8%). 4% of liquid stock-days in 2022 have no 15:00 bar (first bar at or after 15:00 is 15:01 or later). Round 13 took that bar as the print; I drop those days (5 of 358 markdown events of 1.5% or more in design).
- The post-closing volume is often as large as the auction bar's volume (median ratio 0.66 in 2021, 0.80 in 2022 on liquid names; BBRI is the opposite: 1.9M against 45.8M). Either the 15:00 bar does not hold the whole auction for mid-liquidity names, or post-closing trading is real size. I could not tell; it affects only the size gates.
- 1 design markdown row dropped: next open outside the ARB/ARA band (corporate action).
- The pass rule's "positive at 2x costs" is nearly unreachable for any rule whose stop is 0.7-1.3% of price: 2x costs are 1-1.5R at these sizes. The prereg's own 2x is harsher than round 13's by a tick on each limit fill; the verdict is the same under both.
- The brief's episode split cannot be applied to this window: one bear episode (23 sessions), in validation. Replaced by calendar months in the prereg; moot as no finalist exists.
- `trades.py` has an unused `f_slip` argument (harmless).

## 9. Files (all in `scripts/research/round14/w4_closing/`)
`PREREG.md`, `prereg.v1.sha256`, `prereg.v2.sha256`, `core.py` (loader, exit simulator, universe), `build_days.py`, `sanity.py` / `sanity.json`, `look1.py`, `look2.py` (counts only), `trades.py` (18 versions and the round-13 replication), `reconcile.py` / `reconcile.json`, `ctrl_pool.py`, `controls.py`, `stats.py`, `design.py` / `design.md` / `design.json`, `finalists.json`, `looks.json`, `r13style_2x.py` / `r2x.json`, `tables.py` / `tables.md`, `explore_gap.py` / `explore_gap.json`, `check_c.py`, `spot.py`, this report. Bulk files (day table, trades, control pool, ~130 MB) are in `work/` (git-ignored); every script re-creates them.
There is no `validate.py`: with no finalist it would have nothing to read; the one that a later round writes must refuse to run without `finalists.json` and its recorded hash.
