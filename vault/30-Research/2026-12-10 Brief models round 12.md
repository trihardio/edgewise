---
type: research
market: [idx, crypto]
tags: [research, brief, ihsg, crypto, forecast, conformal, calibration, challengers, round-12]
source: claude
updated: 2026-12-10
---
# Brief prediction models, round 12 (2026-12-10)

Asked by Rassam on 2026-12-10 (overnight, through the lead, workstream W4): improve the Brief's prediction models.
That covered:
- range bands that hold their stated level under drift;
- a champion and challenger tournament scored live;
- calibrated probabilities;
- a live scorecard in the Brief.

Everything was pre-registered first in `scripts/research/brief_r12/PREREG.md`.

## Verdict
- **The bands now hold their level, which they did not live.**
  - An online conformal correction is applied to the IHSG next-session band, the crypto hourly bands and the crypto
    next-day bands.
  - It passed its pre-registered ship rule in all three. Details: [[2026-12-10 Brief conformal bands]].
  - On the live hourly log, the 80% bands held 79.4% instead of 72.4%.
  - The cost: bands about 5-7% wider on average, and a slightly worse interval score.
- **No direction edge was found.** Several challengers passed design by noise-sized margins and now run in shadow.
  - New drivers: ECB rupiah, nickel and coal, Deribit DVOL.
  - New model classes: bagged, regime.
  - Only a pre-registered live test can promote one. Details: [[2026-12-10 Brief challengers and calibration]].
- **Calibrated probabilities:**
  - The 08:45 IHSG chance is sharpened (it was under-confident).
  - The crypto next-day chance is shrunk towards 50% (it was over-confident).
  - Neither change can flip a side.
- **The Brief shows a live scorecard per call.** It covers:
  - the champion's hit rate with a 95% interval;
  - the range held, corrected against the model's own;
  - challengers in shadow, and the ones that failed design.

## Choices made overnight (recommended option taken, Rassam asleep)
1. **Step size per family, by the pre-registered rule:**
   - QT η 0.1 for the IHSG and crypto next-day bands;
   - η 0.03 for crypto hourly (η 0.1 there was 1.116× wider, over the 1.10 cap).
2. **The IHSG band ships even though it is narrower now.** It is about 0.7× the model's band, because the model's
   80% band held 83.6% over the last 250 sessions. The rule passed, and a miss widens it again quickly.
3. **ARLP stands in for coal.** There is no free coal price series past 2025-12-26.
   - NICK.L (WisdomTree Nickel) stands in for LME nickel.
   - Both are listed securities, not the commodity.
4. **Challengers on near-equal gains are admitted.** Alts next hour with DVOL gained +0.19e-4 log-loss. The rule says
   "at least", and live shadowing costs nothing but a log row.
5. **Temperatures:**
   - IHSG 08:45: a = 1.195.
   - Bitcoin and alts next day: 0.2 and 0.31, shown chance only.
   - None for the 16:30 call or the hourly calls (not off).
6. **The January 2027 hourly refit is kept** (see below).

## The January 2027 hourly refit: kept
**The live direction record is poor.** On 1-9 Dec, the hourly call was right in 44.2% of 138 hours for Bitcoin and
44.2% for alts. Its 2024-26 test was 53.5% and 53.0%; one-sided p = 0.018 and 0.024. That is one week, one falling
market, and dependent hours.

**An early refit would not change that.** It would add 138 hours to about 24,000 training rows. The calls already say
there is no measured edge ([[2026-12-01 Crypto hourly forecast]]). The part that was broken live, the band coverage,
is fixed by the conformal correction, not by a refit.

**The refit stays in January.** The champion is now logged in `data/brief-shadow.csv`, so its live record grows in
the scorecard.

**Reopen it early if the hourly hit is still below 50% at 720 live calls per side** (the same N the tournament uses).

## Not tested (no free history)
- Deribit option skew (live chain only).
- Liquidations (live stream only).
- Spot ETF flows.
- Newcastle coal and LME nickel prices.
- Broker summaries.

Their absence is stated in PREREG Part B.

## What runs where
- **Champion and challenger chances** are logged before each outcome to `data/brief-shadow.csv`:
  - IHSG 16:30: any time before the next 09:00 Jakarta open, from the brief's 20-minute loop (`brief/daily.py`).
  - IHSG 08:45: only once the US night and the Asian opens are in. The Mac must be awake between about 08:20 and 09:00.
  - Crypto: with each hourly and daily forecast.
- **Bitcoin's hourly high and low bands** are logged with their outcomes to `data/crypto-hourly-reach.csv`.
- **New price inputs** in the IHSG cache:
  - NICK.L and ARLP from Yahoo;
  - `ECB:USDIDR` from the ECB, published 16:00 Frankfurt and used from the next morning.

## Files
**Code:**
- `src/edgewise/brief/{conformal,challengers,tournament}.py` (new).
- `predict.py`, `build.py`, `outlook.py`, `backtest.py`, `crypto_hourly.py`, `crypto_daily.py`, `daily.py`.
- `config/brief_conformal.json`, `config/brief_challengers.json`.

**UI:**
- `ui/src/brief/ModelScore.tsx` and `modelscore.css`.
- `Call.tsx`, `CryptoForecast.tsx`, `Outlook.tsx`, `api.ts`.

**Tests:** `tests/test_brief_conformal.py`, `tests/test_brief_tournament.py`.

**Research:** `scripts/research/brief_r12/` (PREREG, scripts, `*_out.txt`); data in `data/results/research/brief_r12/`.
