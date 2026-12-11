---
type: backtest
strategy: "Brief range bands: online conformal correction (round 12)"
symbols: [IDX:COMPOSITE, BINANCE:BTCUSDT.P, "alts basket (50 most traded USDT-M perps except Bitcoin)"]
timeframe: 1h, 1d
period: "IHSG 2010-2019 design, 2020-01 → 2026-12 test; crypto 2021-01 → 2023-12 design, 2024-01 → 2026-10/11 test; live crypto hourly log 2026-12-01 → 2026-12-09"
engine: quantile tracking (Angelopoulos, Candès, Tibshirani 2023) and ACI (Gibbs, Candès 2021) on a normalised score, delayed feedback
verdict: pass
tags: [backtest, brief, ihsg, crypto, range, conformal, round-12]
source: claude
updated: 2026-12-10
---
# 2026-12-10 Brief conformal bands

Part A of [[2026-12-10 Brief models round 12]]. Pre-registered before any result in
`scripts/research/brief_r12/PREREG.md`. Code: `src/edgewise/brief/conformal.py`, `scripts/research/brief_r12/bands.py`.

**Verdict: all three band families pass the pre-registered ship rule and are live.** On the test periods, the stated
level holds within about 2 points in every family, and no period drifts far from it. The bands are about 5-7% wider
on average. On the live crypto hourly log, the 80% band held 79.4% instead of 72.4%.

## Method
- **Score:** a band [lo, hi] and an outcome y give s = max(lo − y, y − hi) / (hi − lo), so a miss is s > 0.
- **Correction:** the shown band is [lo − q·w, hi + q·w], with w = hi − lo and q clipped to [−0.45, 5]. A negative q
  narrows the band.
- **Quantile tracking (QT):** q += η·(miss − α) once each outcome is known. A miss widens the band; a hit narrows it.
- **ACI:** the target level moves with misses; q is the (1 − α_t) quantile of the last W scores.
- **No lookahead:** an outcome only updates q after it is known, so the hourly band at t + 1h uses nothing after t.
  A test checks the delay (`tests/test_brief_conformal.py`).
- **Choice:** one candidate per family is chosen on the design years. The rule is the lowest coverage error, averaged
  over months (hourly) or quarters (daily, IHSG), with a mean width of at most 1.10× the base. The interval score is
  the tiebreak.
- **Ship rule:** on the test period, the candidate must have (1) lower coverage error, (2) a worst period closer to
  the level, and (3) a mean width of at most 1.10× the base.

## Results (err = mean absolute gap from the level per period, in points)

| Family | Chosen | Design: base → chosen | Test: base → chosen | Worst period, test | Width, test | Interval score, test |
|---|---|---|---|---|---|---|
| IHSG next session, 50% and 80% | QT η 0.1 | 5.21 → 1.76 | 6.59 → 2.17 | 21.52 → 6.94 | ×1.064 | 4.123 → 4.171 |
| Crypto next day, close/high/low | QT η 0.1 | 4.24 → 1.08 | 3.49 → 1.06 | 8.03 → 2.91 | ×1.071 | 8.538 → 8.795 |
| Crypto hourly, close h 1-4, Bitcoin high/low h 1-4 | QT η 0.03 | 2.44 → 0.30 | 1.71 → 0.33 | 5.25 → 1.10 | ×1.050 | 2.598 → 2.634 |

Sources:
- Design: `scripts/research/brief_r12/design_{ihsg,daily,hourly}_out.txt`.
- Test: `test_{ihsg,daily,hourly}_out.txt`.
- JSON: `data/results/research/brief_r12/`.

**IHSG test, 2020-2026 (n = 1,672 sessions):**
- 80% band: held 80.3% → 80.0%. Quarters more than 5 points low: 6 of 28 → 1 of 28.
- 50% band: held 50.0% → 50.1%. Quarters more than 5 points low: 9 of 28 → 0 of 28.

**Crypto next day, 2024-2026 (n = 1,065 per band):** the worst band was Bitcoin's low.
- Held 78.3% → 79.9%.
- Quarters more than 5 points low: 5 of 12 → 0 of 12.

**Crypto hourly, 2024-2026 (about 24,670 per band):**
- Every band holds 80.0%.
- Months more than 5 points low: up to 4 of 34 → 0 of 34.

**The interval score is slightly worse in every family** (lower is better). The correction buys steady coverage; it
does not buy sharper bands. That is the stated aim, and the honest trade.

## Live replays (reported, not used to choose)

**Crypto hourly log**, `data/crypto-forecasts.csv`, 1-9 Dec 2026, about 135 outcomes per band. Source:
`scripts/research/brief_r12/live_hourly_out.txt`.
- **Pooled 80% close bands:** held 72.4% (model) → 79.4% (corrected), over 1,084 band outcomes.
- **Worst band, Bitcoin +3h:** 65.9% → 77.8%, with the band 1.36× wider.
- **Alts +1h:** 76.6% → 79.6%, 1.11× wider.
- **Bitcoin's bands widen most** (×1.17-1.36). That is the price of fixing its under-coverage.

**IHSG brief context**, 2022-06-23 → 2026-12-08, n = 1,073. Source: `scripts/research/brief_r12/ihsg_live_out.txt`.
- **80% band, all sessions:** 80.1% corrected vs 80.2% model.
- **80% band, last 250 sessions:** 80.4% corrected vs 83.6% model. The model's band was too wide lately.
- **Width now:** the corrected bands are about 0.70× (50%) and 0.68× (80%) the model's. On 9 Dec, the 80% band was
  5,161-5,319 against the model's 5,124-5,356.
- **Saved briefs (13):** the 80% band held 11 of 13 corrected vs 13 of 13 model. On the 7 briefs written before the
  next open (the real forecasts), both held 7 of 7. Too few to judge either way.

## What changed in the app
- **IHSG:** `brief/build._range_bands` applies the IHSG correction, so the Brief, Outlook and backtest all get it.
  - `low{50,80}` and `high{50,80}` are the corrected band; `*_model` keeps the model's band.
  - The Outlook record gains `held50_model` and `held80_model`.
- **Crypto hourly:** `crypto_hourly` corrects each band from its own log, replayed with delayed feedback.
  - `close_model` and friends keep the model's band.
  - `sides.*.bands_live` gives n, q, held for the model and the corrected band, with Wilson intervals.
  - Bitcoin's high and low bands are logged with their outcomes in the new `data/crypto-hourly-reach.csv`.
  - A row is written once; its outcome `y` is filled in when known.
- **Crypto next day:** `crypto_daily` does the same from `data/crypto-daily-forecasts.csv`.
- **Settings:** method, step size and the design-end state of q per band live in `config/brief_conformal.json`
  (22 bands), written by `bands.py state`.
- **Logs:** the forecast logs keep the model's raw band, so the replay can always be recomputed.

## Limits
- **One extra look at the IHSG band's test period.** The period was read before for the band's coverage; this method
  is new. It is declared as such in PREREG.
- **The crypto test periods were already spent for direction** (look 2 for the range).
- **The IHSG band is narrower than the model's right now** (about 0.7×). A miss widens it again by 0.08·w per side.
  Watch the live record in the Brief's scorecard.
- **No refit of the base bands.** The correction sits on top of them.
