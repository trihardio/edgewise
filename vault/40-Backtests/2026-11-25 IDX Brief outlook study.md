---
type: backtest
strategy: "[[IDX Daily Brief]]"
symbols: [IHSG (Jakarta Composite)]
timeframe: 1d
period: 2022-06-01 → 2026-11-24
engine: outlook study (scripts/research/brief_outlook_study.py)
verdict: range kept; no direction edge at 16:30; the US night calls the close only through the gap
tags: [backtest, idx, brief, ihsg, outlook]
source: claude
updated: 2026-11-25
---
# 2026-11-25 IDX Brief outlook study

Re-measurement of the [[IDX Daily Brief]]'s IHSG outlook: the next-session range, the direction, the opening gap and
the size of the move, at two decision moments, with no look-ahead. Code: `src/edgewise/brief/outlook.py`
(`frame`, `outlook_view`). Every table below is reproduced by `.venv/bin/python scripts/research/brief_outlook_study.py`
from the cached data. Tests: `tests/test_brief_outlook.py`.

**In one line:** the brief's ATR range band is already the best of 12 variants, so it stays. At 16:30 no feature
called the next close. At 08:45 the S&P 500's night calls the close (59.1% out of sample against 49.1% for "always
up"), but all of it arrives in the opening gap. From the open, the same rule is worse than always saying "down".

> [!warning] Second look at the out-of-sample period
> 2025-06-01 on was already used once by D-038 (range 82.4%, US-night rule 60.9%). Every out-of-sample figure here is
> a second look at the same sessions. Only a forward test on sessions after 2026-11-24 is proof.

## Method
- **Decision moments.**
  - **16:30 Jakarta on day D:** the brief's time. It uses only bars final by then (`data.known_at`, `data.decision_time`).
  - **08:45 Jakarta before session D+1:** the US close is known and the open is not. Features named `m_*` are the move
    between the close known at 16:30 and the close known at 08:45 on the next session's day. They are 0 when there
    was no US session that night.
- **Targets (session D+1 of the composite):**
  - close-to-close direction;
  - opening gap (open against D's close);
  - open-to-close direction (what an entry at the open gets);
  - the day's low and high against D's close (the range);
  - the size of the move, |close-to-close|.
- **Periods:**
  - in-sample (IS) 2022-06-01 to 2025-05-31, split into IS-1 (to 2023-11-30) and IS-2;
  - out-of-sample (OOS) 2025-06-01 to 2026-11-24.
  An effect counts only when it holds in both IS halves and in OOS.
- **Features tried: 42.**
  - **At 16:30 (28):**
    - IHSG: 1- and 5-session return, distance from MA20 and MA50, Parkinson σ and its rank;
    - breadth: share of liquid stocks up, share above MA20;
    - foreign net flow as a share of value traded: the day, 5 and 20 sessions, and a z-score against the past 250;
    - the previous US session: S&P 500, Nasdaq, Dow, EIDO, VIX change and level, US 10-year;
    - dollar index, gold, WTI, copper, USD/IDR, Bitcoin;
    - same-day Nikkei, Hang Seng and Shanghai (each final before 16:30; a holiday there gives no value, not a stale one).
  - **At 08:45 (14):** the US night for the same markets, the VIX level, and EIDO's residual (EIDO's night minus
    IHSG's day in dollars, `m_eido − (ret1 − m_usdidr)`). EIDO is a US-listed Indonesia ETF.
- **Added series:** `BTC-USD` in `brief/data.py → OUTSIDE`. Yahoo's crypto day is the UTC calendar day, so it is
  marked final at 23:59 UTC. The cache was refreshed with `data.update(full=True, stocks=False)` on 2026-11-25:
  17 outside symbols, 5 years.
  - **Rejected:** coal (Yahoo `MTF=F`: 1,004 of 1,026 bars flat, ends 2025-12) and Newcastle coal (`NCF=F`, no data).
    No free daily palm-oil or nickel series is on Yahoo.
- **Range scoring.** A band "held" when the next low and high were both inside. Width is (high − low) / close. The
  pinball (quantile) loss of the two bounds, in basis points, rewards calibration and narrowness together; lower is
  better.
- **Direction scoring.**
  - **Single features:** Spearman IC per period, and the sign hit rate with the polarity taken from the full IS.
  - **Combined model:** ridge regression (α = 50) on features standardised with the training rows' own mean and sd,
    refit on the first session of each month on every past session (expanding window).
  - **Night scores:** equal weights, z-scores from past data only.
- **How many tests:** 42 features × 4 targets = 168 single tests, 13 range variants, 4 ridge models, 2 night scores,
  8 regime conditions, a weekday table. At |t| ≥ 2 about 8 of the 168 would pass by chance; requiring the same sign
  in IS-1, IS-2 and OOS is the guard.

## Bar sanity (before trusting any series)
- **The composite's open is broken in 2022-23.** On Yahoo's `^JKSE` (the exchange's index summary has no open), the
  open equals the prior close on 63 sessions of 2022 and 136 of 2023. It sits outside the exchange's own high-low on
  38 and 60 sessions. From 2024 on: 0, 1, 0.
- **The open also changed meaning.** The exchange ran its pre-opening auction for 5.4% of traded stocks through
  2024-11, 43.8% in 2024-12, and 54-57% in 2025-Q1 (about 75% by 2026).
  - Before 2025 the index "opened" with about 95% of its stocks still at yesterday's price.
  - So the gap and open-to-close are read only from 2025-01-01 (`outlook.OPEN_FROM`).
  - That leaves 90 in-sample sessions (2025-01 to 05, **thin**) and 357 out of sample.
- **Estimators that use the open are only testable from 2025.** Yang-Zhang and Garman-Klass have no in-sample
  sessions here and 226 comparable OOS sessions.
  - Live, Yahoo usually has no `^JKSE` bar at 16:30. The 2026-11-24 bar was still missing on 2026-11-25, so its open
    is the prior close.
  - An open-based σ would be missing on the newest day.
- **Outside markets:** no zero prices.
  - Unchanged closes are few: dollar index 17, EIDO 20, US 10-year 16 of about 1,255.
  - Silver has many high = low bars. Only closes are used.
- **The study's own check:** the "ATR empirical" band rebuilt in `outlook.bands` matches the brief's band exactly
  (IS 78.8% / 50.2%, OOS 82.5% / 51.8%, the same as D-038 and D-043 with one more session).

## What was found
**1. Range: kept as it is.**
- Neither the Itô view nor any other σ beat the ATR-scaled empirical band (tables 1).
  - In-sample pinball loss: 42.2 bp at 50% and 26.6 bp at 80%.
  - The best alternative: Parkinson empirical 42.4 / 26.9.
  - OOS: ATR 72.9 / 47.3; the next best, EWMA, 75.1 / 50.2.
- **The lognormal step (Itô: log move ~ N(−σ²/2, σ²), the day's extreme by the reflection principle) is too narrow.**
  - At the 80% target it held 72.7% (close-to-close σ), 76.6% (EWMA) and 72.7% (Parkinson) in-sample.
  - IDX days have fat tails and an overnight gap that a diffusion does not have.
  - The drift correction −σ²/2 is about −0.005% a day at σ = 1%: it does not matter at this horizon.
  - Parkinson, a range-only σ, misses the gap, as in [[Volatility Estimators]].
- **Conditioning on the VIX bucket added nothing.** In-sample loss 42.2 / 26.6, the same as the plain band.
- **Re-reading the band at 08:45 from past sessions after the same kind of S&P 500 night is about as good, not
  better.**
  - Pinball loss: −1.5% and −0.9% in IS-2, −3.7% and 0% OOS.
  - Its 80% band held 74.6% and 79.9%, against 77.5% and 82.5% for the evening band.
  - Before 2024 there was too little history per kind of night, so it fell back to the evening band (IS-1 identical).
  - It is shown as a conditional table so the reader sees where the band moves after a big night. It is not a
    replacement.

**2. Direction at 16:30: no edge.**
- None of the 28 features held across all three periods (table 3, close-to-close).
- The ridge model on all 28 scored 49.4% in-sample (always "up" 53.5%, 697 sessions) and 46.0% OOS (always "up"
  49.3%, 359 sessions). This confirms D-038's 48.4%.
- **Foreign flow z-score:** IC +0.13 in IS-2 and +0.12 OOS, but −0.03 in IS-1. Not shown; a forward-test candidate
  at most.

**3. The morning (08:45): one factor, and it lives in the gap.**
- **Nine night features held on close-to-close:** S&P 500, Nasdaq, Dow, EIDO, EIDO residual, VIX change (−), US
  10-year (−), dollar index (−) and Bitcoin. They are one "risk-on night" factor seen nine ways.
- **The plain rule "follow the S&P 500 night's sign" stays the best tool.**
  - It scored 58.7% / 52.7% / 59.1% (IS-1 / IS-2 / OOS).
  - Always "up" scored 52.5% / 52.7% / 49.1%.
- **Combining did not beat it.**
  - The ridge model on all 42 features: 53.8% IS, 51.5% OOS.
  - An equal-weight score of the 8 night features selected on in-sample data alone: 60.6% / 60.8% in-sample, but
    54.9% OOS (IC 0.15 against the S&P rule's 0.22).
  - A five-part score scored 56.5% OOS, but it was picked after seeing which signs flipped out of sample, so that
    figure is contaminated and not used.
- **The night shows up in the opening gap, not after it** (2025 on).
  - The S&P night against the gap: IC 0.53 (IS-2, 86 sessions, thin) and 0.42 (OOS, 349).
  - The same rule against open-to-close: IC −0.04 and +0.04, hit 43.0% and 51.9%.
  - Always "down" from the open scored 55.8% and 57.0% on those sessions.
  - A predictable gap is not a trade at the open.
  - EIDO's residual behaves the same way: gap IC 0.33 / 0.23, open-to-close −0.06 / +0.02.
- **The open habit (2025 on).**
  - The composite gapped up on 72.2% (IS-2, 90) and 72.0% (OOS, 357) of sessions, by +0.15% and +0.13% on average.
  - Then it closed above its open only 44.4% and 42.9% of the time (average −0.19% and −0.21%).
  - Stock-level data says the same (`scripts/research/idx_brief/RESEARCH_LOG.md`: overnight gap +0.14%, intraday
    negative).
  - Practical reading: do not chase the open. It is not a short trade for a retail cash account.
- **The day's own strength reaches the next open, then fades.** Fourteen features predicted the gap with the same
  sign and |t| ≥ 2 in IS-2 and OOS:
  - seven known at 16:30: 1-session return, distance from MA20 and MA50, the share of stocks up, the share above
    MA20, foreign flow and its z-score;
  - seven night features.
  None predicted open-to-close.

**4. Size of the move: predictable, and already mostly in the ATR band.**
- 17 features held for |close-to-close|.
- Moves are bigger after high volatility, below the MAs, after foreign net selling, with weak breadth and with a high
  VIX (table 3, size).
- All 8 regime conditions in `outlook.CONDITIONS` moved the size the same way in IS-1, IS-2 and OOS (table 5).
  - Two are thin in one half: low volatility in IS-2 has 5 sessions; breadth over 70% in IS-1 has 7.
  - None moved the direction the same way in all three periods.
  - The view uses them for a one-line regime read and never for direction.
  - The list was settled with OOS visible.
- **Weekday:** nothing stable (about 70 sessions per cell, thin).

## What `outlook_view(ctx, i)` returns
- `date`, `decision_time`, `verdict` (one paragraph), `base` (all past sessions: count, up rate, average and average
  absolute move).
- `range`: the brief's band (low50 / high50 / low80 / high80), widths, how often each held over the last 250 resolved
  sessions, and the finding.
- `regime`: the active conditions, each with sessions, up rate, average and average absolute move, and a `thin` flag,
  plus a `line`.
- `direction_at_close`: `edge: false`, the base up rate and the finding.
- `morning`:
  - by S&P night: sessions, up rate, average move, and from 2025 the average gap and the open-to-close up rate;
  - the band by kind of night;
  - the S&P rule's hit rate on the close and from the open.
- `open_habit`: since 2025, the gap-up rate, the average gap, the open-to-close up rate and the average open-to-close.
- `not_tested`, `source`.
- Every rate carries its `sessions`. Everything is computed from sessions before `i`.
- `tests/test_brief_outlook.py` proves that truncating all data after day D leaves the feature rows and the view for
  D unchanged (synthetic data). A planted leak, the open habit reading day D's own outcome, makes it fail.
- A one-off check on the real cache cut after 2025-09-15 gave the same view as the full cache.

## Not tested, and why
- **GEX:** historical open interest is paid (D-057); snapshots must build up first.
- **Liquidation map:** crypto only, and the history is paid (D-060).
- **VIX decomposition:** needs daily S&P 500 option smiles.
- These can only be shown as live context labelled "not tested". The view lists them in `not_tested`.
- **Coal, palm oil and nickel:** no clean free daily series.
- **Broker summary and intraday order flow:** paid data.

## What a forward test must show (sessions after 2026-11-24)
- **The 80% band** holds 75-85% over the next 60 sessions. The morning band's pinball loss is not worse than the
  evening band's.
- **The S&P night rule** calls the close on at least 55% of at least 60 sessions with a US night. From the open it
  does no better than always saying "down". If it does better, the gap finding is wrong.
- **The open habit** stays: open-to-close up on under 50% of 60 sessions.
- **The foreign-flow z-score:** IC above 0 over 120 sessions before it is shown at all.

## Limits
- One index and about 1,200 sessions, with OOS already seen once.
- The gap and open-to-close have 90 thin in-sample sessions.
- The composite's open is Yahoo's and cannot be checked against the exchange.
- Foreign flow is the shares × close proxy (D-038).
- Morning features use the next session's 08:45, so holiday nights are counted correctly. `build.morning_table` uses
  the next calendar day, so its counts differ a little.

Links: [[IDX Daily Brief]] · [[2026-11-24 IDX Brief day-by-day]] · [[Volatility Estimators]] · [[VIX]] ·
[[Itô's Lemma]] · [[Gamma Exposure (GEX)]] · [[Liquidation Heatmap]] · [[Probability and Statistics for Trading]] ·
[[Decision Log]] (D-035, D-038, D-043, D-057, D-060)

## Full tables (output of the study script)

### 0. Bar sanity

| IHSG (year) | sessions | close missing | high = low | open = prior close | open outside high-low |
|---|---|---|---|---|---|
| 2021 | 28 | 0 | 0 | 0 | 0 |
| 2022 | 246 | 0 | 0 | 63 | 38 |
| 2023 | 239 | 0 | 0 | 136 | 60 |
| 2024 | 237 | 0 | 0 | 0 | 0 |
| 2025 | 236 | 0 | 0 | 1 | 0 |
| 2026 | 215 | 0 | 0 | 0 | 0 |

Share of traded stocks with an exchange opening price (pre-opening auction), by month:

| month | % with open |
|---|---|
| 2024-07 | 5.4 |
| 2024-08 | 5.4 |
| 2024-09 | 5.4 |
| 2024-10 | 5.4 |
| 2024-11 | 5.4 |
| 2024-12 | 43.8 |
| 2025-01 | 56.8 |
| 2025-02 | 56.5 |
| 2025-03 | 54.4 |

Outside markets (whole cache): bars, unchanged closes, zero prices, open = prior close

| outside symbol | bars | first | last | stale_close | zero | open_eq_prev |
|---|---|---|---|---|---|---|
| 000001.SS | 1214 | 2021-11-23 | 2026-11-25 | 0 | 0 | 0 |
| BTC-USD | 1827 | 2021-11-25 | 2026-11-25 | 0 | 0 | 68 |
| CL=F | 1259 | 2021-11-23 | 2026-11-25 | 3 | 0 | 37 |
| DX-Y.NYB | 1259 | 2021-11-23 | 2026-11-25 | 17 | 0 | 91 |
| EIDO | 1255 | 2021-11-24 | 2026-11-24 | 20 | 0 | 35 |
| GC=F | 1260 | 2021-11-23 | 2026-11-25 | 6 | 0 | 21 |
| HG=F | 1260 | 2021-11-23 | 2026-11-25 | 5 | 0 | 19 |
| SI=F | 1259 | 2021-11-23 | 2026-11-25 | 0 | 0 | 2 |
| USDIDR=X | 1302 | 2021-11-23 | 2026-11-25 | 8 | 0 | 7 |
| ^DJI | 1255 | 2021-11-24 | 2026-11-24 | 0 | 0 | 0 |
| ^GSPC | 1255 | 2021-11-24 | 2026-11-24 | 0 | 0 | 0 |
| ^HSI | 1231 | 2021-11-23 | 2026-11-25 | 0 | 0 | 0 |
| ^IXIC | 1255 | 2021-11-24 | 2026-11-24 | 0 | 0 | 0 |
| ^JKSE | 1202 | 2021-11-23 | 2026-11-25 | 0 | 0 | 199 |
| ^N225 | 1223 | 2021-11-22 | 2026-11-25 | 0 | 0 | 0 |
| ^TNX | 1256 | 2021-11-23 | 2026-11-24 | 16 | 0 | 12 |
| ^VIX | 1258 | 2021-11-23 | 2026-11-24 | 5 | 0 | 26 |

### 1. Next-session range: coverage (both low and high inside), mean width, pinball loss

| IS-1 (2022-06-01 to 2023-11-30) | n | held50% | width50% | loss50bp | held80% | width80% | loss80bp |
|---|---|---|---|---|---|---|---|
| ATR empirical (current brief) | 356.0 | 50.3 | 1.5 | 32.5 | 80.1 | 2.3 | 20.1 |
| atr empirical | 356.0 | 50.3 | 1.5 | 32.5 | 80.1 | 2.3 | 20.1 |
| close_to_close empirical | 349.0 | 45.6 | 1.6 | 33.6 | 78.8 | 2.4 | 20.7 |
| ewma empirical | 349.0 | 45.8 | 1.5 | 32.7 | 79.7 | 2.3 | 19.7 |
| parkinson empirical | 350.0 | 48.9 | 1.5 | 32.7 | 79.1 | 2.3 | 20.5 |
| garman_klass empirical | 0.0 |  |  |  |  |  |  |
| yang_zhang empirical | 0.0 |  |  |  |  |  |  |
| close_to_close Ito (lognormal, no fit) | 371.0 | 41.0 | 1.5 | 35.2 | 70.9 | 2.2 | 21.7 |
| ewma Ito (lognormal, no fit) | 371.0 | 42.6 | 1.5 | 34.2 | 76.5 | 2.2 | 20.7 |
| parkinson Ito (lognormal, no fit) | 371.0 | 41.8 | 1.5 | 33.6 | 76.0 | 2.1 | 20.7 |
| atr empirical, by VIX bucket (16:30) | 356.0 | 50.0 | 1.5 | 32.5 | 78.1 | 2.2 | 20.2 |
| atr empirical, by S&P night bucket (08:45) | 356.0 | 50.3 | 1.5 | 32.5 | 80.1 | 2.3 | 20.1 |
| atr empirical, by abs S&P night (08:45) | 356.0 | 49.4 | 1.5 | 32.5 | 78.1 | 2.2 | 20.3 | 

| IS-2 (2023-12-01 to 2025-05-31) | n | held50% | width50% | loss50bp | held80% | width80% | loss80bp |
|---|---|---|---|---|---|---|---|
| ATR empirical (current brief) | 347.0 | 50.1 | 2.1 | 52.2 | 77.5 | 3.0 | 33.2 |
| atr empirical | 347.0 | 50.1 | 2.1 | 52.2 | 77.5 | 3.0 | 33.2 |
| close_to_close empirical | 347.0 | 58.8 | 2.3 | 56.1 | 81.8 | 3.6 | 35.4 |
| ewma empirical | 347.0 | 59.1 | 2.3 | 55.0 | 81.0 | 3.5 | 35.2 |
| parkinson empirical | 347.0 | 50.1 | 2.0 | 52.2 | 76.7 | 3.0 | 33.3 |
| garman_klass empirical | 0.0 |  |  |  |  |  |  |
| yang_zhang empirical | 0.0 |  |  |  |  |  |  |
| close_to_close Ito (lognormal, no fit) | 347.0 | 54.5 | 2.2 | 55.9 | 74.6 | 3.2 | 35.4 |
| ewma Ito (lognormal, no fit) | 347.0 | 55.9 | 2.3 | 54.9 | 76.7 | 3.2 | 35.1 |
| parkinson Ito (lognormal, no fit) | 347.0 | 41.5 | 1.8 | 52.2 | 69.2 | 2.6 | 34.6 |
| atr empirical, by VIX bucket (16:30) | 347.0 | 48.7 | 2.0 | 52.1 | 75.8 | 3.0 | 33.2 |
| atr empirical, by S&P night bucket (08:45) | 347.0 | 47.0 | 2.0 | 51.4 | 74.6 | 2.8 | 32.9 |
| atr empirical, by abs S&P night (08:45) | 347.0 | 47.3 | 2.0 | 52.3 | 74.9 | 2.9 | 33.8 | 

| IS (2022-06-01 to 2025-05-31) | n | held50% | width50% | loss50bp | held80% | width80% | loss80bp |
|---|---|---|---|---|---|---|---|
| ATR empirical (current brief) | 703.0 | 50.2 | 1.8 | 42.2 | 78.8 | 2.7 | 26.6 |
| atr empirical | 703.0 | 50.2 | 1.8 | 42.2 | 78.8 | 2.7 | 26.6 |
| close_to_close empirical | 696.0 | 52.2 | 1.9 | 44.8 | 80.3 | 3.0 | 28.0 |
| ewma empirical | 696.0 | 52.4 | 1.9 | 43.8 | 80.3 | 2.9 | 27.4 |
| parkinson empirical | 697.0 | 49.5 | 1.8 | 42.4 | 77.9 | 2.7 | 26.9 |
| garman_klass empirical | 0.0 |  |  |  |  |  |  |
| yang_zhang empirical | 0.0 |  |  |  |  |  |  |
| close_to_close Ito (lognormal, no fit) | 718.0 | 47.5 | 1.9 | 45.2 | 72.7 | 2.7 | 28.4 |
| ewma Ito (lognormal, no fit) | 718.0 | 49.0 | 1.9 | 44.2 | 76.6 | 2.7 | 27.6 |
| parkinson Ito (lognormal, no fit) | 718.0 | 41.6 | 1.6 | 42.6 | 72.7 | 2.3 | 27.5 |
| atr empirical, by VIX bucket (16:30) | 703.0 | 49.4 | 1.8 | 42.2 | 77.0 | 2.6 | 26.6 |
| atr empirical, by S&P night bucket (08:45) | 703.0 | 48.6 | 1.8 | 41.8 | 77.4 | 2.5 | 26.4 |
| atr empirical, by abs S&P night (08:45) | 703.0 | 48.4 | 1.8 | 42.3 | 76.5 | 2.6 | 26.9 | 

| OOS (2025-06-01 to 2026-11-23) | n | held50% | width50% | loss50bp | held80% | width80% | loss80bp |
|---|---|---|---|---|---|---|---|
| ATR empirical (current brief) | 359.0 | 51.8 | 2.8 | 72.9 | 82.5 | 4.5 | 47.3 |
| atr empirical | 359.0 | 51.8 | 2.8 | 72.9 | 82.5 | 4.5 | 47.3 |
| close_to_close empirical | 359.0 | 49.6 | 3.0 | 78.5 | 81.6 | 5.1 | 53.9 |
| ewma empirical | 359.0 | 51.3 | 2.9 | 75.1 | 82.5 | 4.8 | 50.2 |
| parkinson empirical | 359.0 | 51.3 | 2.8 | 75.3 | 81.3 | 4.7 | 50.0 |
| garman_klass empirical | 226.0 | 50.4 | 3.3 | 84.0 | 85.0 | 5.6 | 54.0 |
| yang_zhang empirical | 226.0 | 53.5 | 3.5 | 86.0 | 85.0 | 5.9 | 55.6 |
| close_to_close Ito (lognormal, no fit) | 359.0 | 55.4 | 3.2 | 78.6 | 78.0 | 4.6 | 53.3 |
| ewma Ito (lognormal, no fit) | 359.0 | 62.1 | 3.3 | 76.0 | 83.6 | 4.7 | 50.8 |
| parkinson Ito (lognormal, no fit) | 359.0 | 46.5 | 2.6 | 74.4 | 72.1 | 3.8 | 51.1 |
| atr empirical, by VIX bucket (16:30) | 359.0 | 51.5 | 2.9 | 72.3 | 83.0 | 4.5 | 46.9 |
| atr empirical, by S&P night bucket (08:45) | 359.0 | 52.6 | 2.8 | 70.2 | 79.9 | 4.1 | 47.3 |
| atr empirical, by abs S&P night (08:45) | 359.0 | 52.4 | 2.9 | 72.9 | 81.9 | 4.5 | 48.3 | 

| OOS, only sessions where every method has a band | n | held50% | width50% | loss50bp | held80% | width80% | loss80bp |
|---|---|---|---|---|---|---|---|
| ATR empirical (current brief) | 226.0 | 54.0 | 3.3 | 80.9 | 84.1 | 5.2 | 50.7 |
| atr empirical | 226.0 | 54.0 | 3.3 | 80.9 | 84.1 | 5.2 | 50.7 |
| close_to_close empirical | 226.0 | 55.8 | 3.7 | 88.4 | 85.8 | 6.2 | 60.1 |
| ewma empirical | 226.0 | 54.0 | 3.4 | 83.6 | 86.7 | 5.7 | 55.2 |
| parkinson empirical | 226.0 | 53.5 | 3.3 | 83.7 | 82.7 | 5.5 | 54.2 |
| garman_klass empirical | 226.0 | 50.4 | 3.3 | 84.0 | 85.0 | 5.6 | 54.0 |
| yang_zhang empirical | 226.0 | 53.5 | 3.5 | 86.0 | 85.0 | 5.9 | 55.6 |
| close_to_close Ito (lognormal, no fit) | 226.0 | 60.2 | 3.9 | 88.8 | 81.4 | 5.6 | 58.8 |
| ewma Ito (lognormal, no fit) | 226.0 | 68.1 | 4.0 | 85.0 | 86.3 | 5.7 | 55.9 |
| parkinson Ito (lognormal, no fit) | 226.0 | 49.6 | 3.1 | 82.1 | 74.3 | 4.5 | 55.4 |
| atr empirical, by VIX bucket (16:30) | 226.0 | 52.7 | 3.4 | 79.7 | 86.3 | 5.3 | 49.7 |
| atr empirical, by S&P night bucket (08:45) | 226.0 | 56.6 | 3.4 | 77.5 | 82.7 | 4.9 | 50.5 |
| atr empirical, by abs S&P night (08:45) | 226.0 | 55.3 | 3.5 | 81.4 | 84.1 | 5.3 | 52.3 | 


### 2. Baselines

| period | sessions (close-to-close) | up close % | avg move % | avg abs move % | sessions with a real open | open-to-close up % | gap up % | avg abs gap % | avg open-to-close % |
|---|---|---|---|---|---|---|---|---|---|
| IS-1 | 371.00 | 52.83 | -0.00 | 0.51 | 0.00 |  |  |  |  |
| IS-2 | 347.00 | 53.60 | 0.01 | 0.77 | 90.00 | 44.44 | 72.22 | 0.56 | -0.19 |
| IS | 718.00 | 53.20 | 0.00 | 0.64 | 90.00 | 44.44 | 72.22 | 0.56 | -0.19 |
| OOS | 359.00 | 49.17 | -0.07 | 1.07 | 357.00 | 42.86 | 71.99 | 0.50 | -0.21 |

### 3. Single features: Spearman IC and sign hit rate per period (polarity from the full in-sample IC)

Features tried: 28 at 16:30 and 14 at 08:45 (42), each against 4 targets. 'holds' = |IS t| >= 2 and the same IC sign in IS-1, IS-2 and OOS.


#### Target: next session close-to-close

| feature | IS-1 n | IS-1 IC | IS-1 hit% | IS-2 n | IS-2 IC | IS-2 hit% | OOS n | OOS IC | OOS hit% | IS t | holds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ret1 | 371 | -0.109 | 52.8 | 347 | 0.0233 | 51.3 | 359 | 0.0796 | 47.1 | -0.839 |  |
| ret5 | 371 | -0.011 | 50.1 | 347 | 0.0713 | 53.6 | 359 | 0.0439 | 49.6 | 1.03 |  |
| d20 | 371 | -0.0383 | 47.4 | 347 | 0.0213 | 52.2 | 359 | 0.0199 | 51 | 0.0888 |  |
| d50 | 371 | -0.0954 | 51.5 | 347 | 0.0231 | 48.7 | 359 | 0.0233 | 47.9 | -0.266 |  |
| sig_parkinson | 355 | 0.0465 | 50.7 | 347 | 0.133 | 54.5 | 359 | -0.00254 | 49 | 2.36 |  |
| vol_rank | 355 | 0.0475 | 50.7 | 346 | 0.0953 | 54.3 | 358 | -0.00365 | 49.2 | 2.1 |  |
| adv_share | 368 | -0.0587 | 47.3 | 344 | 0.0462 | 50 | 357 | 0.0436 | 51.8 | 0.168 |  |
| above20_share | 367 | 0.0241 | 49.6 | 341 | 0.0304 | 53.7 | 356 | 0.0314 | 50.8 | 0.857 |  |
| foreign | 371 | -0.0428 | 47.4 | 347 | 0.124 | 57.9 | 359 | 0.102 | 52.4 | 1.5 |  |
| foreign5 | 371 | 0.013 | 50.4 | 347 | 0.0771 | 52.2 | 359 | -0.00853 | 49.3 | 1.44 |  |
| foreign20 | 371 | -0.0722 | 52.3 | 347 | -0.0149 | 49.9 | 359 | 0.00776 | 48.2 | -0.719 |  |
| foreign_z | 371 | -0.0348 | 47.7 | 347 | 0.132 | 59.4 | 359 | 0.115 | 53.5 | 1.71 |  |
| spx | 371 | -0.0734 | 49.6 | 347 | -0.00232 | 46.7 | 359 | 0.00692 | 47.6 | -0.926 |  |
| ndx | 371 | -0.103 | 50.7 | 347 | -0.0219 | 50.4 | 359 | 0.0216 | 47.1 | -1.52 |  |
| dji | 371 | -0.0477 | 49.3 | 347 | 0.0536 | 58.5 | 359 | -0.0247 | 48.2 | 0.156 |  |
| eido | 367 | -0.0653 | 56.7 | 344 | -0.0312 | 52 | 352 | 0.0255 | 49.7 | -1.15 |  |
| vix | 369 | 0.00726 | 46.9 | 344 | 0.0278 | 49.1 | 358 | -0.00352 | 50.3 | 0.397 |  |
| vix_level | 371 | -0.0364 | 48 | 347 | 0.0651 | 51.6 | 359 | -0.0289 | 44.3 | 0.464 |  |
| tnx | 366 | 0.0567 | 51.4 | 346 | 0.0404 | 48.6 | 351 | -0.0208 | 50.4 | 1.18 |  |
| dxy | 363 | 0.0606 | 49.3 | 342 | 0.00653 | 48 | 353 | 0.004 | 49.6 | 0.858 |  |
| gold | 367 | -0.0551 | 52.9 | 347 | -0.0167 | 47.6 | 357 | -0.0795 | 55.7 | -0.791 |  |
| wti | 369 | 0.00576 | 50.9 | 347 | -0.0675 | 55.6 | 358 | -0.12 | 52.8 | -0.826 |  |
| copper | 370 | -0.0513 | 52.7 | 344 | -0.0499 | 49.7 | 358 | -0.0209 | 52.5 | -1.24 |  |
| usdidr | 371 | -0.0742 | 48.8 | 346 | -0.0265 | 55.2 | 353 | -0.0249 | 52.1 | -1.46 |  |
| btc | 371 | -0.118 | 54.2 | 347 | 0.022 | 46.1 | 359 | 0.0547 | 47.9 | -1.02 |  |
| nikkei | 350 | -0.0876 | 53.4 | 324 | 0.00571 | 47.5 | 336 | -0.0334 | 50 | -0.81 |  |
| hsi | 353 | -0.0894 | 53.3 | 332 | 0.0222 | 49.4 | 346 | 0.0263 | 50.3 | -0.778 |  |
| shanghai | 348 | -0.0103 | 48.3 | 326 | 0.0345 | 49.7 | 337 | -0.102 | 46 | 0.331 |  |
| m_spx | 358 | 0.227 | 58.7 | 336 | 0.169 | 52.7 | 350 | 0.223 | 59.1 | 4.96 | yes |
| m_ndx | 358 | 0.214 | 55.6 | 336 | 0.155 | 54.2 | 350 | 0.211 | 59.4 | 4.53 | yes |
| m_dji | 358 | 0.216 | 56.1 | 336 | 0.171 | 55.1 | 350 | 0.19 | 57.1 | 4.84 | yes |
| m_eido | 354 | 0.0887 | 52.3 | 333 | 0.191 | 58.3 | 343 | 0.159 | 55.7 | 3.83 | yes |
| m_eido_resid | 354 | 0.218 | 59.3 | 333 | 0.18 | 58.6 | 343 | 0.133 | 52.8 | 5.16 | yes |
| m_vix | 356 | -0.17 | 55.3 | 335 | -0.186 | 57.3 | 351 | -0.214 | 54.7 | -4.43 | yes |
| m_vix_level | 371 | -0.0788 | 54.4 | 347 | 0.0109 | 49.3 | 359 | -0.118 | 57.9 | -0.673 |  |
| m_tnx | 353 | -0.068 | 54.4 | 335 | -0.0923 | 54 | 343 | -0.0246 | 50.7 | -2.1 | yes |
| m_dxy | 352 | -0.165 | 56.2 | 333 | -0.18 | 59.5 | 344 | -0.122 | 53.2 | -4.49 | yes |
| m_gold | 356 | 0.065 | 54.5 | 337 | 0.121 | 55.2 | 349 | -0.033 | 47.6 | 2.42 |  |
| m_wti | 356 | 0.107 | 56.5 | 337 | 0.0691 | 52.5 | 350 | -0.13 | 45.4 | 2.3 |  |
| m_copper | 358 | 0.0773 | 53.6 | 335 | 0.0541 | 52.2 | 350 | 0.104 | 54 | 1.72 |  |
| m_usdidr | 371 | 0.0574 | 45 | 346 | -0.0655 | 54.3 | 353 | 0.0129 | 49.3 | -0.387 |  |
| m_btc | 371 | 0.197 | 57.1 | 347 | 0.143 | 54.5 | 359 | 0.231 | 59.1 | 4.42 | yes |

#### Target: next session open-to-close (2025 on)

| feature | IS-1 n | IS-1 IC | IS-1 hit% | IS-2 n | IS-2 IC | IS-2 hit% | OOS n | OOS IC | OOS hit% | IS t | holds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ret1 | 0 |  |  | 90 | 0.06 | 54.4 | 357 | -0.0305 | 48.7 | 0.569 |  |
| ret5 | 0 |  |  | 90 | 0.141 | 60 | 357 | -0.0148 | 44.3 | 1.34 |  |
| d20 | 0 |  |  | 90 | 0.0103 | 57.8 | 357 | -0.0567 | 46.2 | 0.098 |  |
| d50 | 0 |  |  | 90 | -0.0457 | 41.1 | 357 | -0.0544 | 53.8 | -0.434 |  |
| sig_parkinson | 0 |  |  | 90 | 0.214 | 47.8 | 357 | 0.0491 | 50.1 | 2.03 |  |
| vol_rank | 0 |  |  | 90 | 0.0963 | 47.8 | 356 | 0.0462 | 50.3 | 0.913 |  |
| adv_share | 0 |  |  | 89 | 0.0323 | 59.6 | 355 | -0.0576 | 50.7 | 0.396 |  |
| above20_share | 0 |  |  | 90 | 0.0442 | 54.4 | 354 | -0.0571 | 46 | 0.419 |  |
| foreign | 0 |  |  | 90 | 0.161 | 61.1 | 357 | 0.0109 | 53.2 | 1.53 |  |
| foreign5 | 0 |  |  | 90 | 0.0617 | 54.4 | 357 | -0.0424 | 49.3 | 0.585 |  |
| foreign20 | 0 |  |  | 90 | -0.071 | 44.4 | 357 | -0.0363 | 47.6 | -0.674 |  |
| foreign_z | 0 |  |  | 90 | 0.186 | 60 | 357 | 0.025 | 49.6 | 1.76 |  |
| spx | 0 |  |  | 90 | 0.0212 | 57.8 | 357 | 0.0195 | 53.5 | 0.201 |  |
| ndx | 0 |  |  | 90 | 0.0223 | 52.2 | 357 | 0.0257 | 51.3 | 0.211 |  |
| dji | 0 |  |  | 90 | 0.00451 | 56.7 | 357 | 0.0187 | 50.4 | 0.0428 |  |
| eido | 0 |  |  | 90 | 0.107 | 56.7 | 350 | 0.0645 | 53.7 | 1.02 |  |
| vix | 0 |  |  | 90 | -0.0166 | 54.4 | 356 | -0.02 | 52 | -0.157 |  |
| vix_level | 0 |  |  | 90 | 0.0503 | 44.4 | 357 | -0.0165 | 46.8 | 0.477 |  |
| tnx | 0 |  |  | 90 | 0.233 | 57.8 | 350 | -0.0311 | 48.9 | 2.21 |  |
| dxy | 0 |  |  | 88 | -0.0443 | 53.4 | 351 | -0.00566 | 51.3 | -0.407 |  |
| gold | 0 |  |  | 90 | -0.0304 | 56.7 | 355 | -0.0842 | 56.1 | -0.288 |  |
| wti | 0 |  |  | 90 | 0.0858 | 46.7 | 356 | -0.112 | 46.1 | 0.814 |  |
| copper | 0 |  |  | 90 | 0.0182 | 46.7 | 356 | -0.0502 | 48.3 | 0.173 |  |
| usdidr | 0 |  |  | 90 | 0.13 | 45.6 | 351 | -0.0988 | 43.6 | 1.23 |  |
| btc | 0 |  |  | 90 | 0.0504 | 52.2 | 357 | 0.0381 | 52.9 | 0.478 |  |
| nikkei | 0 |  |  | 81 | -0.182 | 60.5 | 334 | -0.0424 | 50.3 | -1.64 |  |
| hsi | 0 |  |  | 86 | 0.0587 | 48.8 | 344 | 0.0251 | 52.9 | 0.544 |  |
| shanghai | 0 |  |  | 84 | 0.162 | 50 | 335 | -0.138 | 45.1 | 1.49 |  |
| m_spx | 0 |  |  | 86 | -0.0356 | 57 | 349 | 0.0441 | 48.1 | -0.386 |  |
| m_ndx | 0 |  |  | 86 | -0.0143 | 57 | 349 | 0.0374 | 46.7 | -0.211 |  |
| m_dji | 0 |  |  | 86 | -0.0781 | 58.1 | 349 | 0.0322 | 46.1 | -0.757 |  |
| m_eido | 0 |  |  | 86 | -0.0349 | 44.2 | 342 | -0.0261 | 49.7 | -0.265 |  |
| m_eido_resid | 0 |  |  | 86 | -0.0634 | 54.7 | 342 | 0.0167 | 47.1 | -0.588 |  |
| m_vix | 0 |  |  | 86 | 0.0537 | 58.1 | 350 | -0.0504 | 49.4 | 0.536 |  |
| m_vix_level | 0 |  |  | 90 | 0.0795 | 42.2 | 357 | -0.0341 | 46.2 | 0.754 |  |
| m_tnx | 0 |  |  | 86 | -0.00575 | 58.1 | 342 | -0.00619 | 52 | -0.103 |  |
| m_dxy | 0 |  |  | 86 | -0.24 | 54.7 | 343 | -0.0904 | 54.2 | -2.16 |  |
| m_gold | 0 |  |  | 87 | 0.00771 | 49.4 | 348 | -0.113 | 46.6 | 0.0369 |  |
| m_wti | 0 |  |  | 87 | -0.095 | 54 | 349 | -0.0879 | 56.4 | -0.866 |  |
| m_copper | 0 |  |  | 87 | -0.0302 | 51.7 | 349 | -0.0118 | 47.6 | -0.312 |  |
| m_usdidr | 0 |  |  | 89 | -0.0361 | 58.4 | 351 | 0.0331 | 49.9 | -0.343 |  |
| m_btc | 0 |  |  | 90 | 0.259 | 56.7 | 357 | 0.0829 | 56 | 2.45 |  |

#### Target: next session gap (2025 on)

| feature | IS-1 n | IS-1 IC | IS-1 hit% | IS-2 n | IS-2 IC | IS-2 hit% | OOS n | OOS IC | OOS hit% | IS t | holds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ret1 | 0 |  |  | 90 | 0.29 | 66.7 | 357 | 0.252 | 59.4 | 2.75 |  |
| ret5 | 0 |  |  | 90 | 0.143 | 67.8 | 357 | 0.167 | 61.6 | 1.35 |  |
| d20 | 0 |  |  | 90 | 0.25 | 58.9 | 357 | 0.201 | 63 | 2.37 |  |
| d50 | 0 |  |  | 90 | 0.228 | 53.3 | 357 | 0.181 | 64.7 | 2.17 |  |
| sig_parkinson | 0 |  |  | 90 | 0.0275 | 62.2 | 357 | -0.0913 | 46.2 | 0.26 |  |
| vol_rank | 0 |  |  | 90 | -0.0904 | 37.8 | 356 | -0.0986 | 53.7 | -0.857 |  |
| adv_share | 0 |  |  | 89 | 0.223 | 47.2 | 355 | 0.226 | 50.4 | 2.09 |  |
| above20_share | 0 |  |  | 90 | 0.264 | 66.7 | 354 | 0.218 | 59 | 2.51 |  |
| foreign | 0 |  |  | 90 | 0.261 | 53.3 | 357 | 0.225 | 48.7 | 2.48 |  |
| foreign5 | 0 |  |  | 90 | 0.108 | 44.4 | 357 | 0.0694 | 49.3 | 1.02 |  |
| foreign20 | 0 |  |  | 90 | 0.00998 | 36.7 | 357 | 0.0889 | 43.4 | 0.0947 |  |
| foreign_z | 0 |  |  | 90 | 0.296 | 61.1 | 357 | 0.234 | 60.2 | 2.81 |  |
| spx | 0 |  |  | 90 | 0.00747 | 52.2 | 357 | -0.0299 | 54.1 | 0.0708 |  |
| ndx | 0 |  |  | 90 | 0.0425 | 51.1 | 357 | 0.00132 | 54.6 | 0.403 |  |
| dji | 0 |  |  | 90 | 0.0261 | 53.3 | 357 | -0.114 | 51.5 | 0.248 |  |
| eido | 0 |  |  | 90 | -0.0316 | 44.4 | 350 | -0.0327 | 52 | -0.3 |  |
| vix | 0 |  |  | 90 | 0.0549 | 44.4 | 356 | 0.0486 | 48.6 | 0.521 |  |
| vix_level | 0 |  |  | 90 | 0.22 | 70 | 357 | -0.0117 | 42.3 | 2.09 |  |
| tnx | 0 |  |  | 90 | 0.148 | 50 | 350 | 0.00422 | 51.7 | 1.4 |  |
| dxy | 0 |  |  | 88 | -0.0245 | 52.3 | 351 | -0.00627 | 49 | -0.247 |  |
| gold | 0 |  |  | 90 | -0.0721 | 48.9 | 355 | 0.00626 | 49.9 | -0.684 |  |
| wti | 0 |  |  | 90 | -0.123 | 56.7 | 356 | 0.0089 | 47.8 | -1.17 |  |
| copper | 0 |  |  | 90 | -0.0692 | 50 | 356 | -0.017 | 47.8 | -0.656 |  |
| usdidr | 0 |  |  | 90 | -0.0158 | 51.1 | 351 | 0.0373 | 49.3 | -0.15 |  |
| btc | 0 |  |  | 90 | 0.196 | 62.2 | 357 | 0.0876 | 52.4 | 1.86 |  |
| nikkei | 0 |  |  | 81 | -0.0463 | 50.6 | 334 | 0.0296 | 47.3 | -0.417 |  |
| hsi | 0 |  |  | 86 | -0.0477 | 48.8 | 344 | 0.0597 | 45.9 | -0.443 |  |
| shanghai | 0 |  |  | 84 | -0.147 | 51.2 | 335 | 0.0763 | 41.2 | -1.35 |  |
| m_spx | 0 |  |  | 86 | 0.533 | 65.1 | 349 | 0.417 | 64.8 | 4.82 |  |
| m_ndx | 0 |  |  | 86 | 0.534 | 60.5 | 349 | 0.393 | 64.5 | 4.84 |  |
| m_dji | 0 |  |  | 86 | 0.526 | 61.6 | 349 | 0.399 | 60.5 | 4.79 |  |
| m_eido | 0 |  |  | 86 | 0.468 | 68.6 | 342 | 0.432 | 62.9 | 4.31 |  |
| m_eido_resid | 0 |  |  | 86 | 0.328 | 58.1 | 342 | 0.232 | 53.2 | 3.05 |  |
| m_vix | 0 |  |  | 86 | -0.494 | 61.6 | 350 | -0.351 | 60.9 | -4.47 |  |
| m_vix_level | 0 |  |  | 90 | 0.0292 | 70 | 357 | -0.169 | 37.3 | 0.277 |  |
| m_tnx | 0 |  |  | 86 | -0.0811 | 57 | 342 | -0.093 | 49.7 | -0.777 |  |
| m_dxy | 0 |  |  | 86 | 0.0553 | 48.8 | 343 | -0.178 | 45.2 | 0.489 |  |
| m_gold | 0 |  |  | 87 | -0.011 | 40.2 | 348 | 0.295 | 39.9 | -0.132 |  |
| m_wti | 0 |  |  | 87 | 0.0616 | 51.7 | 349 | -0.129 | 51.3 | 0.531 |  |
| m_copper | 0 |  |  | 87 | 0.088 | 58.6 | 349 | 0.356 | 62.5 | 0.779 |  |
| m_usdidr | 0 |  |  | 89 | -0.00361 | 50.6 | 351 | -0.000245 | 47.3 | -0.0468 |  |
| m_btc | 0 |  |  | 90 | 0.404 | 62.2 | 357 | 0.361 | 57.1 | 3.84 |  |

#### Target: next session size of move |close-to-close|

| feature | IS-1 n | IS-1 IC | IS-2 n | IS-2 IC | OOS n | OOS IC | IS t | holds |
|---|---|---|---|---|---|---|---|---|
| ret1 | 371 | -0.038 | 347 | -0.131 | 359 | -0.145 | -2.27 | yes |
| ret5 | 371 | -0.104 | 347 | -0.193 | 359 | -0.286 | -3.83 | yes |
| d20 | 371 | -0.0825 | 347 | -0.227 | 359 | -0.357 | -4.18 | yes |
| d50 | 371 | -0.164 | 347 | -0.281 | 359 | -0.341 | -5.82 | yes |
| sig_parkinson | 355 | 0.129 | 347 | 0.237 | 359 | 0.229 | 6.81 | yes |
| vol_rank | 355 | 0.139 | 346 | 0.243 | 358 | 0.255 | 7 | yes |
| adv_share | 368 | -0.0451 | 344 | -0.0745 | 357 | -0.164 | -1.17 |  |
| above20_share | 367 | -0.174 | 341 | -0.238 | 356 | -0.317 | -4.79 | yes |
| foreign | 371 | -0.0772 | 347 | -0.151 | 359 | -0.194 | -3.37 | yes |
| foreign5 | 371 | -0.115 | 347 | -0.261 | 359 | -0.259 | -5.53 | yes |
| foreign20 | 371 | -0.0941 | 347 | -0.29 | 359 | -0.274 | -5.8 | yes |
| foreign_z | 371 | -0.105 | 347 | -0.117 | 359 | -0.203 | -2.66 | yes |
| spx | 371 | -0.126 | 347 | -0.0725 | 359 | -0.105 | -2.3 | yes |
| ndx | 371 | -0.125 | 347 | -0.0647 | 359 | -0.0995 | -2.36 | yes |
| dji | 371 | -0.092 | 347 | -0.11 | 359 | -0.0923 | -2.38 | yes |
| eido | 367 | -0.0986 | 344 | -0.0951 | 352 | -0.103 | -2.16 | yes |
| vix | 369 | 0.021 | 344 | 0.0251 | 358 | 0.00685 | 0.647 |  |
| vix_level | 371 | 0.165 | 347 | 0.12 | 359 | 0.124 | 5.86 | yes |
| tnx | 366 | 0.0288 | 346 | 0.00363 | 351 | -0.0806 | 0.0542 |  |
| dxy | 363 | 0.0981 | 342 | -0.0564 | 353 | 0.0251 | 0.371 |  |
| gold | 367 | -0.0191 | 347 | -0.0177 | 357 | -0.0931 | 0.00673 |  |
| wti | 369 | -0.0614 | 347 | -0.0336 | 358 | 0.0241 | -1.35 |  |
| copper | 370 | -0.0497 | 344 | 0.00197 | 358 | -0.0804 | -0.339 |  |
| usdidr | 371 | -0.0088 | 346 | 0.0855 | 353 | 0.0843 | 1.14 |  |
| btc | 371 | -0.025 | 347 | -0.024 | 359 | -0.0373 | -0.629 |  |
| nikkei | 350 | -0.13 | 324 | -0.0324 | 336 | -0.0589 | -1.85 |  |
| hsi | 353 | -0.0536 | 332 | 0.0858 | 346 | -0.00904 | 0.868 |  |
| shanghai | 348 | 0.054 | 326 | 0.126 | 337 | -0.0541 | 2.46 |  |
| m_spx | 358 | -0.0797 | 336 | -0.0273 | 350 | -0.0131 | -0.98 |  |
| m_ndx | 358 | -0.0691 | 336 | -0.0154 | 350 | -0.031 | -0.828 |  |
| m_dji | 358 | -0.0644 | 336 | -0.0303 | 350 | 0.0216 | -1.03 |  |
| m_eido | 354 | -0.072 | 333 | -0.0639 | 343 | -0.0684 | -1.62 |  |
| m_eido_resid | 354 | -0.0545 | 333 | 0.0151 | 343 | 0.0629 | -0.465 |  |
| m_vix | 356 | 0.0835 | 335 | -0.015 | 351 | -0.0146 | 0.806 |  |
| m_vix_level | 371 | 0.193 | 347 | 0.131 | 359 | 0.139 | 6.29 | yes |
| m_tnx | 353 | -0.0159 | 335 | 0.0342 | 343 | -0.0591 | -0.353 |  |
| m_dxy | 352 | 0.0168 | 333 | -0.0032 | 344 | -0.0476 | -0.0572 |  |
| m_gold | 356 | -0.00116 | 337 | -0.095 | 349 | -0.0696 | -0.86 |  |
| m_wti | 356 | -0.0513 | 337 | 0.0282 | 350 | 9.21e-05 | -0.386 |  |
| m_copper | 358 | -0.091 | 335 | 0.0286 | 350 | 0.0234 | -0.508 |  |
| m_usdidr | 371 | -0.037 | 346 | 0.002 | 353 | 0.0297 | -0.514 |  |
| m_btc | 371 | 0.0264 | 347 | 0.00873 | 359 | 0.061 | 0.781 |  |

### 4. Walk-forward combined models (ridge, monthly refit, expanding window)

| model | period | n | hit % | always-up % | confident half hit % | IC | R2 oos % |
|---|---|---|---|---|---|---|---|
| 16:30 set -> close-to-close | IS-1 | 350 | 50.3 | 53.4 | 49.7 | 0.031 | -12.1 |
| 16:30 set -> close-to-close | IS-2 | 347 | 48.4 | 53.6 | 47.7 | -0.0379 | -5.43 |
| 16:30 set -> close-to-close | IS | 697 | 49.4 | 53.5 | 47.3 | -0.0142 | -7.15 |
| 16:30 set -> close-to-close | OOS | 359 | 46 | 49.3 | 41.7 | -0.0498 | -2.61 |
| 08:45 set (16:30 + US night) -> close-to-close | IS-1 | 371 | 55.5 | 52.8 | 59.1 | 0.159 | -33.8 |
| 08:45 set (16:30 + US night) -> close-to-close | IS-2 | 347 | 51.9 | 53.6 | 60.3 | 0.116 | 9.89 |
| 08:45 set (16:30 + US night) -> close-to-close | IS | 718 | 53.8 | 53.2 | 59.3 | 0.129 | -2.27 |
| 08:45 set (16:30 + US night) -> close-to-close | OOS | 359 | 51.5 | 49.3 | 56.7 | 0.168 | 1.83 |
| 08:45 set -> gap (2025 on) | IS-2 | 17 | 64.7 | 94.1 | 55.6 | 0.547 | -56.5 |
| 08:45 set -> gap (2025 on) | IS | 17 | 64.7 | 94.1 | 55.6 | 0.547 | -56.5 |
| 08:45 set -> gap (2025 on) | OOS | 357 | 74.5 | 72 | 83.8 | 0.478 | 11.5 |
| 08:45 set -> open-to-close (2025 on) | IS-2 | 17 | 58.8 | 52.9 | 77.8 | 0.309 | -9.34 |
| 08:45 set -> open-to-close (2025 on) | IS | 17 | 58.8 | 52.9 | 77.8 | 0.309 | -9.34 |
| 08:45 set -> open-to-close (2025 on) | OOS | 357 | 55.5 | 42.9 | 57.5 | 0.04 | -5.98 |
| rule: follow S&P night sign -> cc | IS-1 | 358 | 58.7 | 52.5 |  | 0.227 |  |
| rule: follow S&P night sign -> cc | IS-2 | 336 | 52.7 | 52.7 |  | 0.169 |  |
| rule: follow S&P night sign -> cc | IS | 694 | 55.8 | 52.6 |  | 0.194 |  |
| rule: follow S&P night sign -> cc | OOS | 350 | 59.1 | 49.1 |  | 0.223 |  |
| rule: follow S&P night sign -> gap | IS-2 | 86 | 65.1 | 70.9 |  | 0.533 |  |
| rule: follow S&P night sign -> gap | IS | 86 | 65.1 | 70.9 |  | 0.533 |  |
| rule: follow S&P night sign -> gap | OOS | 349 | 64.8 | 71.9 |  | 0.417 |  |
| rule: follow S&P night sign -> oc | IS-2 | 86 | 43 | 44.2 |  | -0.0356 |  |
| rule: follow S&P night sign -> oc | IS | 86 | 43 | 44.2 |  | -0.0356 |  |
| rule: follow S&P night sign -> oc | OOS | 349 | 51.9 | 43 |  | 0.0441 |  |
| rule: follow EIDO residual sign -> gap | IS-2 | 86 | 58.1 | 70.9 |  | 0.328 |  |
| rule: follow EIDO residual sign -> gap | IS | 86 | 58.1 | 70.9 |  | 0.328 |  |
| rule: follow EIDO residual sign -> gap | OOS | 342 | 53.2 | 71.6 |  | 0.232 |  |
| rule: follow EIDO residual sign -> oc | IS-2 | 86 | 45.3 | 44.2 |  | -0.0634 |  |
| rule: follow EIDO residual sign -> oc | IS | 86 | 45.3 | 44.2 |  | -0.0634 |  |
| rule: follow EIDO residual sign -> oc | OOS | 342 | 52.9 | 42.7 |  | 0.0167 |  |

### 4b. Equal-weight night scores: sign of the mean z-score of the night's moves

IS-selected: every 08:45 feature with |IS t| >= 2 and the same IC sign in both in-sample halves (S&P stands for Nasdaq and Dow; EIDO's residual for EIDO). Five-part: picked AFTER the out-of-sample signs were seen (gold, WTI and the 10-year dropped because they flipped there), so its OOS figure is contaminated.

| score | target | period | n | hit % | always-up % | IC |
|---|---|---|---|---|---|---|
| IS-selected (8 parts) | cc | IS-1 | 371 | 60.6 | 52.8 | 0.258 |
| IS-selected (8 parts) | cc | IS-2 | 347 | 60.8 | 53.6 | 0.285 |
| IS-selected (8 parts) | cc | OOS | 359 | 54.9 | 49.3 | 0.149 |
| IS-selected (8 parts) | gap | IS-2 | 90 | 64.4 | 72.2 | 0.457 |
| IS-selected (8 parts) | gap | OOS | 357 | 61.3 | 72 | 0.408 |
| IS-selected (8 parts) | oc | IS-2 | 90 | 56.7 | 44.4 | 0.14 |
| IS-selected (8 parts) | oc | OOS | 357 | 51.8 | 42.9 | -0.0138 |
| five-part (contaminated) | cc | IS-1 | 371 | 62.5 | 52.8 | 0.279 |
| five-part (contaminated) | cc | IS-2 | 347 | 59.9 | 53.6 | 0.262 |
| five-part (contaminated) | cc | OOS | 359 | 56.5 | 49.3 | 0.245 |
| five-part (contaminated) | gap | IS-2 | 90 | 63.3 | 72.2 | 0.523 |
| five-part (contaminated) | gap | OOS | 357 | 59.1 | 72 | 0.422 |
| five-part (contaminated) | oc | IS-2 | 90 | 46.7 | 44.4 | 0.116 |
| five-part (contaminated) | oc | OOS | 357 | 55.7 | 42.9 | 0.0596 |

### 5. Conditions at 16:30, next session close-to-close (pre-registered list in outlook.CONDITIONS)

| condition | period | n | up % | base up % | avg % | base avg % | avg abs move % | base abs move % |
|---|---|---|---|---|---|---|---|---|
| the IHSG's volatility (Parkinson, 20 sessions) is in the top fifth of its past 250 sessions | IS-1 | 13 | 69.2 | 52.8 | 0.349 | -0.00119 | 0.582 | 0.51 |
| the IHSG's volatility (Parkinson, 20 sessions) is in the top fifth of its past 250 sessions | IS-2 | 151 | 57 | 53.6 | 0.089 | 0.00628 | 0.969 | 0.774 |
| the IHSG's volatility (Parkinson, 20 sessions) is in the top fifth of its past 250 sessions | IS | 164 | 57.9 | 53.2 | 0.11 | 0.00242 | 0.938 | 0.637 |
| the IHSG's volatility (Parkinson, 20 sessions) is in the top fifth of its past 250 sessions | OOS | 107 | 47.7 | 49.3 | -0.0858 | -0.0703 | 1.46 | 1.07 |
| the IHSG's volatility is in the bottom fifth of its past 250 sessions | IS-1 | 134 | 51.5 | 52.8 | -0.0185 | -0.00119 | 0.441 | 0.51 |
| the IHSG's volatility is in the bottom fifth of its past 250 sessions | IS-2 | 5 | 20 | 53.6 | -0.566 | 0.00628 | 0.625 | 0.774 |
| the IHSG's volatility is in the bottom fifth of its past 250 sessions | IS | 139 | 50.4 | 53.2 | -0.0382 | 0.00242 | 0.447 | 0.637 |
| the IHSG's volatility is in the bottom fifth of its past 250 sessions | OOS | 41 | 53.7 | 49.3 | 0.112 | -0.0703 | 0.641 | 1.07 |
| the IHSG is below both MA20 and MA50 | IS-1 | 139 | 54.7 | 52.8 | 0.0153 | -0.00119 | 0.615 | 0.51 |
| the IHSG is below both MA20 and MA50 | IS-2 | 135 | 51.1 | 53.6 | 0.017 | 0.00628 | 0.985 | 0.774 |
| the IHSG is below both MA20 and MA50 | IS | 274 | 52.9 | 53.2 | 0.0161 | 0.00242 | 0.797 | 0.637 |
| the IHSG is below both MA20 and MA50 | OOS | 125 | 48.8 | 49.3 | -0.182 | -0.0703 | 1.6 | 1.07 |
| the IHSG is above both MA20 and MA50 | IS-1 | 138 | 49.3 | 52.8 | -0.0424 | -0.00119 | 0.451 | 0.51 |
| the IHSG is above both MA20 and MA50 | IS-2 | 147 | 55.1 | 53.6 | 0.0318 | 0.00628 | 0.561 | 0.774 |
| the IHSG is above both MA20 and MA50 | IS | 285 | 52.3 | 53.2 | -0.00413 | 0.00242 | 0.508 | 0.637 |
| the IHSG is above both MA20 and MA50 | OOS | 170 | 52.4 | 49.3 | 0.0855 | -0.0703 | 0.715 | 1.07 |
| foreigners were net sellers over the last 20 sessions | IS-1 | 201 | 54.7 | 52.8 | 0.0272 | -0.00119 | 0.556 | 0.51 |
| foreigners were net sellers over the last 20 sessions | IS-2 | 206 | 52.9 | 53.6 | -0.0121 | 0.00628 | 0.918 | 0.774 |
| foreigners were net sellers over the last 20 sessions | IS | 407 | 53.8 | 53.2 | 0.00731 | 0.00242 | 0.739 | 0.637 |
| foreigners were net sellers over the last 20 sessions | OOS | 273 | 48.4 | 49.3 | -0.101 | -0.0703 | 1.19 | 1.07 |
| foreigners were net buyers over the last 20 sessions | IS-1 | 170 | 50.6 | 52.8 | -0.0348 | -0.00119 | 0.455 | 0.51 |
| foreigners were net buyers over the last 20 sessions | IS-2 | 141 | 54.6 | 53.6 | 0.0332 | 0.00628 | 0.563 | 0.774 |
| foreigners were net buyers over the last 20 sessions | IS | 311 | 52.4 | 53.2 | -0.00399 | 0.00242 | 0.504 | 0.637 |
| foreigners were net buyers over the last 20 sessions | OOS | 86 | 52.3 | 49.3 | 0.0258 | -0.0703 | 0.658 | 1.07 |
| under 30% of liquid stocks are above their MA20 | IS-1 | 49 | 65.3 | 52.8 | 0.0865 | -0.00119 | 0.791 | 0.51 |
| under 30% of liquid stocks are above their MA20 | IS-2 | 55 | 49.1 | 53.6 | 0.134 | 0.00628 | 1.24 | 0.774 |
| under 30% of liquid stocks are above their MA20 | IS | 104 | 56.7 | 53.2 | 0.112 | 0.00242 | 1.03 | 0.637 |
| under 30% of liquid stocks are above their MA20 | OOS | 99 | 45.5 | 49.3 | -0.246 | -0.0703 | 1.69 | 1.07 |
| over 70% of liquid stocks are above their MA20 | IS-1 | 7 | 71.4 | 52.8 | 0.175 | -0.00119 | 0.337 | 0.51 |
| over 70% of liquid stocks are above their MA20 | IS-2 | 47 | 66 | 53.6 | 0.165 | 0.00628 | 0.576 | 0.774 |
| over 70% of liquid stocks are above their MA20 | IS | 54 | 66.7 | 53.2 | 0.166 | 0.00242 | 0.545 | 0.637 |
| over 70% of liquid stocks are above their MA20 | OOS | 34 | 44.1 | 49.3 | -0.0299 | -0.0703 | 0.775 | 1.07 |

### 6. After each kind of S&P 500 night (08:45): close-to-close, gap and open-to-close

| IS: S&P 500 night | n | up % | avg % | n with open | avg gap % | open-to-close up % | avg open-to-close % |
|---|---|---|---|---|---|---|---|
| falls 1%+ | 98 | 38.8 | -0.364 | 18 | -0.652 | 55.6 | -0.107 |
| falls 0.25-1% | 140 | 47.9 | -0.0695 | 12 | 0.103 | 50 | -0.168 |
| flat (0.25%) | 174 | 52.3 | 0.00488 | 20 | 0.236 | 40 | -0.116 |
| rises 0.25-1% | 168 | 53 | -0.0156 | 21 | 0.201 | 33.3 | -0.569 |
| rises 1%+ | 114 | 70.2 | 0.369 | 15 | 0.948 | 46.7 | 0.0864 | 

| OOS: S&P 500 night | n | up % | avg % | n with open | avg gap % | open-to-close up % | avg open-to-close % |
|---|---|---|---|---|---|---|---|
| falls 1%+ | 34 | 26.5 | -0.696 | 34 | -0.503 | 38.2 | -0.192 |
| falls 0.25-1% | 78 | 41 | -0.303 | 78 | 0.0574 | 39.7 | -0.36 |
| flat (0.25%) | 90 | 48.9 | -0.0432 | 90 | 0.182 | 43.3 | -0.224 |
| rises 0.25-1% | 111 | 59.5 | 0.167 | 110 | 0.196 | 43.6 | -0.042 |
| rises 1%+ | 37 | 56.8 | 0.214 | 37 | 0.558 | 51.4 | -0.342 | 

Open habit (sessions with a real composite open, 2025 on):

| period | n | gap up % | avg gap % | open-to-close up % | avg open-to-close % |
|---|---|---|---|---|---|
| IS-2 | 90 | 72.2 | 0.153 | 44.4 | -0.187 |
| OOS | 357 | 72 | 0.133 | 42.9 | -0.209 |

### 7. Next session's weekday, close-to-close up rate

| next session | IS-1 up % | IS-1 n | IS-2 up % | IS-2 n | OOS up % | OOS n |
|---|---|---|---|---|---|---|
| Mon | 53.3 | 75 | 50 | 68 | 49.3 | 71 |
| Tue | 54.5 | 77 | 60 | 70 | 52.7 | 74 |
| Wed | 47.9 | 73 | 50 | 70 | 51.4 | 74 |
| Thu | 57.7 | 71 | 48.6 | 70 | 44.4 | 72 |
| Fri | 50.7 | 75 | 59.4 | 69 | 48.5 | 68 |
