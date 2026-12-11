# Brief models, round 12: rules written before any result

Written 2026-12-10 (UTC, about 00:40), before any figure below was computed. Rassam asked (2026-12-10) to "improve idx
and crypto prediction on brief" with "a lot and huge changes from previous models". Earlier rounds: D-072 and D-179
(IHSG call), D-132 (crypto hourly), D-179 (crypto next day). Their test periods are spent for direction, so nothing
here is chosen on them. This round changes how the brief's numbers are *kept honest live*, and adds models that are
judged only on data that does not exist yet.

Nothing in this file may be changed after a result is read. An amendment goes at the end with its time and reason.

## Part A. Adaptive conformal range bands

### Why
The bands are built to hold 80% (and 50% for the IHSG). The live crypto hourly log (1 to 9 Dec 2026) held only 64% to
77% (D-179 note): the bands are fitted on the past and the market's volatility moved. An online correction that
widens a band after misses and narrows it after hits keeps the stated rate under drift (Gibbs and Candes 2021,
"Adaptive conformal inference under distribution shift"; Angelopoulos, Candes and Tibshirani 2023, "Conformal PID
control for time series prediction").

### Bands covered
| Family | Bands | Level | Base band (unchanged) | History for design | Test (spent status) | Live |
|---|---|---|---|---|---|---|
| IHSG next session | low and high both inside (the brief's "held") | 80% and 50% | `build._range_bands` (ATR-scaled quantiles, 250 sessions) | 2010-2019 on Yahoo `^JKSE` OHLC | 2020-01 to 2026-12 (the band's coverage was read before; this method is new) | the exchange's composite in the brief context |
| Crypto hourly | close of Bitcoin and alts, h = 1 to 4; Bitcoin's highest high and lowest low, h = 1 to 4 | 80% | the study's walk-forward band "year" (= the app's model) | 2021-01 to 2023-12 | 2024-01 to 2026-10, look 2 for the range | `data/crypto-forecasts.csv` from 2026-12-01 |
| Crypto next day | close of Bitcoin and alts; Bitcoin's high and low | 80% | the study's walk-forward band "year" | 2021-01 to 2023-12 | 2024-01 to 2026-11, look 2 for the range | `data/crypto-daily-forecasts.csv` |

### Score and adjusted band
For a band [lo, hi] (log or simple move from the close at decision time) and outcome(s) y_lo (the variable the lower
edge bounds) and y_hi (the one the upper edge bounds; for a close band both are the close):

    s = max(lo - y_lo, y_hi - hi) / (hi - lo)              held  <=>  s <= q
    adjusted band = [lo - q (hi - lo), hi + q (hi - lo)]   with q >= -0.45 (width never below 10% of the base)

The base band is q = 0. An outcome joins the update only once it is known (time t + horizon): delayed feedback.

### Candidates (fixed now)
- **QT(eta)**, quantile tracking (Angelopoulos et al. 2023): after each known outcome, q <- q + eta (miss - alpha),
  miss = 1 if s > q of the band that was issued, alpha = 1 - level. eta in {0.01, 0.03, 0.1}.
- **ACI(gamma)**, adaptive conformal inference (Gibbs and Candes 2021): alpha_t <- alpha_t + gamma (alpha - miss),
  q = the (1 - alpha_t) quantile of the last W known scores (W = 500 for hourly, 250 for daily rows), alpha_t clipped
  to [0.005, 0.995]. gamma in {0.005, 0.02}.
- **Base**: q = 0 always.
Start: q = 0 (QT) and alpha_t = alpha (ACI) at the first design row.

### Selection on design (one choice per family)
Coverage error = mean over calendar periods of |held share - level| (months for crypto hourly, quarters for crypto
daily and the IHSG), pooled over the family's bands and levels. Choose the candidate with the smallest coverage error
whose mean width is at most 1.10 times the base's. Ties within 0.2 points: the smaller interval (Winkler) score. If no
candidate beats the base's coverage error, the family keeps the base.

### Ship rule (test, read once per family for this method)
Ship the chosen candidate where, on the test period, (1) its coverage error is below the base's, (2) its worst period
is closer to the level than the base's worst period, and (3) its mean width is at most 1.10 times the base's. The
live crypto hourly log (1 to 9 Dec 2026) is replayed and reported, base against adjusted; it was read for coverage
before (D-179), so it is reported, not used to choose.

### Live
The live tracker starts from the q (or alpha_t) the history replay ends with, stored in `config/brief_conformal.json`,
and replays the live logs on every run. New append-only log for the bands the old logs do not keep (Bitcoin's hourly
high and low): `data/crypto-hourly-reach.csv`.

## Part B. Champion and challengers, judged live

### Rule for every family
- The **champion** is today's model. It alone makes the call until a challenger is promoted.
- **Challengers** run in shadow. Every run logs champion and challengers side by side, before the outcome exists, in
  `data/brief-shadow.csv` (append-only; the first row for a key is kept, never rewritten).
- **Promotion** (automatic, in code): a challenger replaces the champion for that call when all hold on live rows
  scored since the challenger's first logged row:
  1. at least N live calls with an outcome (IHSG 120 sessions; crypto hourly 720 hours per side at h = 1; crypto next
     day 120 days);
  2. an exact one-sided McNemar test on the days where the two disagree on the side (challenger right and champion
     wrong, against the reverse) gives p below 0.05 after a Holm correction across the family's challengers;
  3. its live hit rate is above the live share of the commoner side (always up or always down) over the same rows.
  Until then the brief shows the challenger as "shadow" with its live record, and never uses it for the call.
- Historical figures for a challenger on a spent period are shown as "look k, spent", never as an edge.

### Admission on design (a challenger that fails is reported and not shadowed)
- IHSG: walk-forward 2010-2019 (the D-072 design period, `predict.walk_forward`, the same refits), on the same rows as
  the champion: the challenger's Brier score must not be above the champion's.
- Crypto: walk-forward with quarterly refits from the first full quarter with the new source to 2023-12; on the same
  rows, its log-loss gain over the base rate must be at least that of the same model without the new group, and above 0.

### Challengers
| Family | Name | What is new | Source and when it is known |
|---|---|---|---|
| IHSG 08:45 and 16:30, next session | `rupiah_ecb` | USD/IDR from the ECB's reference rates replaces Yahoo `IDR=X` (bad ticks, memory) in the champion's two rupiah columns | ECB eurofxref-hist (`brief/week._ecb`), set 14:15 Frankfurt: a rate dated D is used from the morning after D (as `predict.late`) |
| same | `nickel_coal` | champion columns plus nickel (WisdomTree Nickel ETC `NICK.L`, London, from 2008) and a coal proxy (Alliance Resource Partners `ARLP`, a US coal producer; no free coal price series lasts past 2025-12-26) 5-day and overnight moves | Yahoo daily closes, London 16:35 and New York 17:00, used from the next morning |
| same | `bagged` | a new model class: 25 ridge-logistic fits on bootstrap rows and random 70% subsets of the champion's columns, averaged (seed fixed) | as the champion |
| same | `regime` | a new model class: the champion's columns plus each column times a high-volatility flag (20-session volatility above its trailing 250-session median) | as the champion |
| Crypto hourly, h = 1, Bitcoin and alts | `dvol` | ridge logistic on the champion's columns plus Deribit DVOL (BTC 30-day implied volatility): 1-hour and 24-hour change, and DVOL minus the last 24 hours' realised volatility; ridge chosen on design from {0.01, 0.1, 1} | Deribit public `get_volatility_index_data`, 1h candles from 2021-03-24; the candle closing at the forecast hour |
| Crypto next day, Bitcoin and alts | `dvol` | ridge logistic on the champion's columns plus DVOL level, 1-day and 7-day change, and DVOL minus 30-day realised volatility; ridge from {0.1, 1, 10} | Deribit daily DVOL, the candle that closed at 00:00 UTC |

Not available free with history (stated, not tested): Deribit option skew (live chain only), liquidations (live stream
only), spot ETF flows, Newcastle coal, LME nickel, broker summaries.

## Part C. Calibration
Reliability table (10 bins of the shown probability, count, mean forecast, share up) on design years: IHSG 2010-2019
walk-forward; crypto hourly and next day 2024-26 test outputs (spent, look 2: used only to decide whether the shown
number is off, never to change a side). Off = expected calibration error above 2 points or any bin with 100+ rows more
than 5 points away. Where off, a symmetric temperature p' = sigmoid(a x logit p) is fitted on the design rows (a > 0,
no intercept, so the side of 50% never changes), and the tier record is recomputed on p'.

## Part D. The live scorecard
Per family: champion and each challenger, live calls with an outcome, hit rate with a 95% Wilson interval, band
coverage (base and adjusted) with its Wilson interval, the promotion status. The brief shows it as tiles and a chart.

## Part E. The January 2027 hourly refit
Kept unless the live record says the stored fit has broken (the hourly band coverage is fixed by Part A, not by a
refit). Decided after Part A's replay; the reason is written in the round's note.
