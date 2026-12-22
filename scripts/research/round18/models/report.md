# Models lab, round 18 (scored 2026-12-22, 10:20 Jakarta)

## Verdict
1. **The ranges keep their promise; the directions do not beat a coin.** Hourly close bands shown since D-183 (10 Dec)
   held 79.7% of 1,708 outcomes against 80% promised. Hourly direction: 47.2% (alts) and 46.9% (Bitcoin) of 360 hours.
2. **No challenger has met its written promotion rule.** None is near the minimum count.
3. **No better range model was found.** 41 tests on design data, none passed. The present model is close to the limit
   of what past prices give. Implied volatility (DVOL) helps the hourly band, by only 0.3% to 0.7%.
4. **The range skill did not turn into money.** 16 volatility-managed overlays on BTC, ETH, the IHSG and the Flow Book:
   none passes on design. No sealed window was opened, and no size rule should change.

## 1. Live record (`live.json`, `live_extra.json`, `week_live.csv`); brackets are 95% intervals

| Forecast | Outcomes | 80% band held, as shown | Model band alone | Direction right | Brier |
|---|---|---|---|---|---|
| Crypto hourly closes, 1-9 Dec (bands replayed, not live) | 1,160 | 79.7% [69, 88] | 73.2% | | |
| Crypto hourly closes, since 10 Dec | 1,708 | **79.7%** [76, 83] | 77.8% [72, 83] | | |
| Next hour, alts | 360 | | | 47.2% [41, 53] | 0.256 |
| Next hour, Bitcoin | 360 | | | 46.9% [42, 52] | 0.255 |
| 4 hours, Bitcoin | 357 | | | 43.1% [36, 51] | 0.258 |
| Next day, Bitcoin close | 13 | 76.9% [50, 92] | 76.9% | 5 of 13 | 0.252 |
| Next day, alts close | 13 | 61.5% [36, 82] | 76.9% | 8 of 13 | 0.245 |
| IHSG 80% band (briefs built before the next open) | 15 | 80.0% [55, 93] | 5 of 7 (since 10 Dec) | | |
| IHSG 50% band, same briefs | 15 | 66.7% [42, 85] | 4 of 7 (since 10 Dec) | | |
| IHSG 08:45 call | 4 | | | 2 of 4 | 0.335 |
| IHSG 16:30 call | 8 | | | 2 of 8 | 0.264 |
| World week, the one file built in time (week to 18 Dec) | 19 | 18 of 19 | | 8 of 19 | |

- A Brier score of 0.25 is a coin. Every hourly score is worse than that.
- Since 10 Dec the correction cost no sharpness: width 2.29% against 2.15%, interval score 3.18 for both.
  Next-day, IHSG and World week counts are too small to judge.

| Challenger against champion | Outcomes / needed | Hit rate | Brier | Holm p | Rule met |
|---|---|---|---|---|---|
| DVOL, alts next hour | 218 / 720 | 51.8% v 48.9% | 0.2506 v 0.2521 | 0.13 | no |
| DVOL, Bitcoin next day | 12 / 120 | 6 v 4 right | 0.2526 v 0.2528 | 0.25 | no |
| DVOL, alts next day | 12 / 120 | 5 v 7 right | 0.2478 v 0.2458 | 1.0 | no |
| IHSG 08:45 rupiah | 4 / 120 | 2 v 2 right | 0.341 v 0.335 | 1.0 | no |
| IHSG 16:30 bagged, nickel and coal, regime | 8 / 120 | 2, 2, 3 v 2 right | all worse | 1.0 | no |
| IHSG 16:30 rupiah | 7 / 120 | 1 of 7 | worse | 1.0 | no |

At 18.2 logged hours a day, DVOL on alts reaches 720 about **18 Jan 2027**. The D-183 trigger (reopen the hourly
direction if under 50% at 720 calls) falls about **10 Jan 2027**, beside the refit that is already due.

### Logging faults
- **Missed hours: 146 of 507 (28.8%) since 1 Dec, 70 of 286 since D-183.** Fewest are missed
  at 16:00 to 19:00 UTC. Likely the Mac asleep (D-172); I did not check the sleep log.
- **IHSG 08:45: 4 of 9 sessions not logged** (10, 15, 17, 18 Dec). At this pace 120 calls take until about October 2027.
- **5 of 222 hours carry a stamp later than the close they forecast** (up to 112 minutes late). The inputs are cut at the
  forecast hour, so I see no leak, but the tournament counts them. Without them DVOL is 51.9% v 49.1%: no change.
- `data/crypto-forecasts.csv` and `crypto-hourly-reach.csv` have **no `made_at` column**: before 10 Dec lateness cannot
  be proved either way.
- Next-day forecasts for 11, 16, 18 and 20 Dec were written over 1 hour late, the worst 12 hours.
- **World week files are written after the fact:** three of four were built when the forecast week was over or under
  way. The file for the week that started 21 Dec does not exist.
- 6 of 21 scored IHSG briefs were rebuilt after the next open, all from before 4 Dec.
- Sound: 1,434 Bitcoin outcomes match Binance's own candles; the shadow and main logs agree on every chance.

## 2. Range models (`ranges.csv`, rules in `PREREG.md`)
Design only: crypto 2021-23, IHSG 2010-19. The ledger marks the later years spent for ranges, so none was read. My
rebuild of today's model matches the stored bands on all 1,095 days. Figures are the gain in interval score over today's
model, after the live correction (odd quarters / even quarters / all). To win: 2% on odd quarters, a gain on even ones,
p below 0.0083 and coverage within 2 points.

| Input | BTC day close | BTC day high | BTC day low | ETH day close | BTC 1h | BTC 4h | IHSG |
|---|---|---|---|---|---|---|---|
| EWMA | -0.5/-1.3/-0.9 | -0.1/-7.3/-3.3 | -2.8/-1.6/-2.2 | 0.0/-1.8/-0.9 | -2.3/-2.9/-2.6 | -2.9/-3.7/-3.2 | -0.4/-0.1/-0.3 |
| HAR, other variance* | 0.8/0.2/0.5 | -0.7/-0.7/-0.7 | 1.3/0.2/0.7 | -0.1/0.3/0.1 | -1.0/-0.7/-0.9 | -0.6/-0.5/-0.6 | -0.1/-0.4/-0.3 |
| Garman-Klass (IHSG: HAR + VIX) | 0.9/0.2/0.5 | -0.9/-0.5/-0.7 | 1.7/0.3/1.0 | -0.1/0.5/0.2 | -0.1/0.0/-0.1 | 0.0/-0.2/-0.1 | 0.2/-0.3/-0.1 |
| + DVOL (2022-23) | 0.7/-2.6/-0.9 | -2.9/2.5/-0.3 | -2.3/-2.3/-2.3 | -1.3/-2.8/-2.0 | **0.3/0.2/0.3** | **0.6/0.8/0.7** | none |
| + downside share (IHSG: last move) | 0.0/-0.2/-0.1 | -0.6/-0.5/-0.6 | 0.4/1.0/0.7 | 0.4/-0.5/0.0 | -0.1/0.0/-0.1 | 0.0/-0.2/-0.1 | 0.7/-0.8/0.0 |
| Blend of four | 1.5/0.4/0.9 | 0.8/-0.7/0.2 | **1.9/1.3/1.6** | 0.3/-0.2/0.0 | -0.2/-0.1/-0.2 | -0.3/-0.4/-0.3 | 0.7/0.1/0.4 |

*Parkinson for the daily and IHSG rows, close-to-close for the hourly ones. Today's model already is a HAR.
Coverage after the correction was 79.9% to 80.1% in every cell. DVOL hourly has bootstrap p 0.000 but fails the 2% size bar.

## 3. Sizing with the forecast (`sizing.csv`), design only
Exposure is high when the forecast is low, compared with constant exposure of the same average size. T30 is the simple
rule, trailing 30-day volatility. Real funding and costs are included.

| Asset, window | Sharpe constant | T30 | Range model | DVOL (own window: base) | Range model, 2x costs |
|---|---|---|---|---|---|
| BTC perp, Mar 2021 to 2023 | 0.10 | -0.00 | -0.07 | 0.11 (0.25) | -0.14 |
| ETH perp, same | 0.49 | 0.47 | 0.38 | 0.02 (0.19) | 0.34 |
| Flow Book, same | 1.42 | 1.49 | 1.31 | 1.15 (0.95) | 0.65 |
| IHSG, 2010-19 | 0.64 | 0.70 | 0.59 | none | 0.51 |

- The range model is worse than constant exposure and worse than T30 on all four. Its weekday term also makes it trade
  47 to 64 times its size a year on crypto.
- Best cell: DVOL on the Flow Book, +0.20 [0.01, 0.37], above the placebo's 95th percentile. It fails because T30 made
  1.09 on the same days, so the gain over the simple rule is 0.06, and drawdown rose (17.0% v 16.0%). By year +16, +19,
  +14 against +16, +16, +9. It is the best of 16, so luck is a fair explanation.
- By year, range model v constant (summed %): BTC -2/+10, -111/-100, +100/+110; ETH +108/+136, -101/-86, +83/+78; Book
  +51/+48, +10/+17, +8/+9. IHSG years are in the file.
- What it does do: risk is steadier. Month-to-month unevenness of volatility fell from 0.36 to 0.30 (BTC), 0.45 to 0.31
  (ETH) and 0.49 to 0.35 (IHSG). T30 did as well or better (0.27, 0.29, 0.35), so the model is not needed for that. R per trade does not apply to overlays.

## 4. Shadow challengers and the rule, written now
- **Add one, unpassed, shadow only:** DVOL as an input to the hourly Bitcoin close band, 1 to 4 hours ahead (1 and 4
  were tested), fitted with the January refit.
- **Rule:** log champion and challenger bands with `made_at`; drop rows stamped after their target closed. Promote only
  after 4,000 logged hours, with a lower mean interval score, a one-sided 5-day-block bootstrap p below 0.05 after Holm
  across the four horizons, and coverage within 3 points of 80%. Otherwise retire it at that count.
- By design-data effect size it needs 158 days of full logging at 4 hours and 335 at 1 hour. The first may be
  decided at 4,000 hours (about 220 days at today's rate); the second probably not.
- **Do not add** the blend for the next-day low: it would need about 706 days. No IHSG or World week challenger earned a
  place. Existing rules (D-183) stay as written.

## Versions, controls, limits
- Versions: 41 range tests; 16 overlays, one of them (Bitcoin's T30 on the book) not in the pre-registration, and it fails.
- Controls: constant exposure, T30, 500 shifted weight paths per overlay; `test_causal.py` passes (no lookahead).
- The DVOL file was read whole and cut in code, not filtered on disk; no later row entered a result.
- The crypto sizing window is under three years with one bear market: Sharpe gaps under about 0.3 cannot be told from noise.
- Not tested: alts range candidates; IHSG Garman-Klass (no open in the cached file); World week range methods; ETH's own
  DVOL; stops set from the range; any look at 2024-26 or IHSG 2020-26.

## One suggestion to the lead
Fix the log before the models: add `made_at` to the hourly log, skip rows stamped after their target, and keep the first
World week file instead of rebuilding it. A missed hour or morning delays every promotion decision.
