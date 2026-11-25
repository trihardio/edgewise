---
type: backtest
strategy: "IHSG direction model (brief/predict.py)"
symbols: [IDX:COMPOSITE]
timeframe: 1d
period: 2004-01-02 → 2026-11-25 (forecasts from 2010; test from 2020-01-01)
engine: walk-forward logistic regression + Monte Carlo
verdict: partial
tags: [backtest, idx, ihsg, prediction, monte-carlo]
source: claude
updated: 2026-11-26
---
# 2026-11-26 IHSG direction model

**Verdict: a 99% hit rate is not reachable, and nothing known at 16:30 calls the IHSG. One call works: at 08:45,
after the US close, the next session's close is called 59.0% of the time against 52.3% for always saying up
(1,662 sessions, 2020 to Nov 2026, out of sample). On the 15% of days when the model is 70% sure or more it was right
72%.** Asked by Rassam: bullish or bearish for the next day, the day after and the week, crashes included, with outside
drivers, backtested with Monte Carlo and refined toward 99%.

Reproduce: `.venv/bin/python scripts/ihsg_predict_study.py` (numbers: `assets/ihsg-direction-model.json`).
Code: `src/edgewise/brief/predict.py`, `story.py`. Screen: Brief → IHSG call. Decision: D-072.

## Method
- **Target.** Up or down: the next session's close against today's (`next`), the session after that against the next
  (`after`), the close five sessions ahead against today's (`week`).
- **Two decision times.** 16:30 Jakarta on session D (evening), and 08:45 before the next session (morning). A US bar
  dated D is not used on the evening of D; it is used the next morning. Asian bars dated D (Tokyo, Hong Kong,
  Shanghai, Seoul, Taipei, Sydney) are final before 16:30. USD/IDR and Bitcoin bars dated D are used from the next
  morning. Yahoo serves today's unfinished bar under today's date: `predict.finished` drops it (tested).
- **Drivers** (Yahoo daily, 2004 on): IHSG's own return, distance from MA20/MA200, volatility; Asia same day; S&P 500,
  Nasdaq, VIX, US 10-year yield, dollar index, USD/IDR, emerging-market stocks (EEM), EIDO, high-yield bonds (HYG), oil,
  gold, copper, MOVE, Bitcoin. 64 evening columns were built; 16 are used (9 more in the morning).
- **Model.** One L2-regularised logistic regression per horizon and decision time, refitted every 250 sessions on all
  earlier sessions whose outcome was already final (walk-forward), features standardised on the training rows.
- **No peeking at the test.** The feature list (16 of 64) and the penalties (0.1 evening, 0.02 morning) were chosen on
  forecasts for 2010-2019 only. 2020 to Nov 2026 was read once, after the choices were frozen.
- **Monte Carlo.** (1) 10,000 block resamples of the test days: the 5th-95th percentile of the hit rate. (2) 2,000
  shuffles of the calls against the outcomes: what luck reaches. (3) A filtered historical simulation of the index
  itself (GARCH volatility, real past days as shocks), checked by rerunning it at 79 past dates.
- **Costs.** None: this is a forecast of the index, which cannot be bought at the close. A trade built on it must be
  tested with costs on the instrument actually traded.

## Results (test period, 2020-01 to 2026-11, out of sample)
| Decision time | Horizon | Calls | Hit rate | Always up | Monte Carlo range | Edge over the base | Luck reaches (95%) | Verdict |
|---|---|---|---|---|---|---|---|---|
| 16:30 | Next session | 1,662 | 52.9% | 52.3% | 50.9 to 55.0% | +0.7 (0.0 to +1.4) | 52.8% | No edge |
| 16:30 | Session after | 1,661 | 52.7% | 52.3% | 50.8 to 54.8% | +0.5 (−0.1 to +1.1) | 52.7% | No edge |
| 16:30 | 5 sessions | 332 | 54.2% | 54.2% | 49.4 to 59.0% | 0.0 (−0.9 to +0.9) | 54.8% | No edge |
| **08:45** | **Next session** | 1,662 | **59.0%** | 52.3% | 57.1 to 60.9% | **+6.7 (+4.5 to +9.0)** | 52.7% | **Edge** |
| 08:45 | Session after | 1,661 | 53.0% | 52.3% | 51.1 to 54.9% | +0.8 (−0.6 to +2.2) | 53.0% | No edge |
| 08:45 | 5 sessions | 332 | 57.2% | 54.2% | 52.7 to 62.0% | +3.0 (−0.3 to +6.3) | 56.0% | Not proven |

"Tomorrow repeats today" scored 48.4% on the test: the IHSG's old day-to-day momentum (lag-1 correlation +0.12 in
2004-2009, +0.04 to +0.05 since 2010) is gone.

**The 08:45 next-session call by confidence** (design period 2010-2019 in brackets):

| Model at least this sure | Share of days | Hit rate |
|---|---|---|
| any | 100% | 59.0% (63.3%) |
| 55% | 71% | 61.6% (66.3%) |
| 60% | 46% | 63.4% (71.1%) |
| 65% | 27% | 69.0% (76.4%) |
| 70% | 15% | 72.2% (81.8%) |

By year: 62%, 57%, 60%, 57%, 56%, 61%, 60% (2020 to 2026); never below the base rate. The test is weaker than the
design period at every level, which is the usual size of the gap between choosing a model and using it.

**Crashes and shocks.** Days that moved 2% or more (113 in the test, 57% of them falls): called 64.6% at 08:45, 45.1%
at 16:30. Of the 12 largest moves since 2020 the 08:45 model was right on 9: every large fall that started abroad
(Mar 2020, 8 Apr 2025: 2% chance up before a −7.9% session). It was wrong on 16 Oct 2026 (−11.6%, model 69% up),
28 Jan 2026 (−7.3%, 72% up) and 10 Sep 2020 (−5.0%, 68% up): shocks that began in Jakarta or during the session,
which no overnight number contains.

**Monte Carlo simulation of the index** (filtered historical simulation, 2,500-session window, 5,000 paths). Rerun
at 79 dates since 2020 on what was known then: the close 5 sessions later fell inside the 5-95% band 91.1% of the
time (target 90%) and inside the 25-75% band 41.8% (target 50%); 1 session ahead: 91.3% and 51.3% (80 dates). Its
up-or-down guess was right 49 to 53%: it sizes risk, it does not call direction.

**Which levels matter** (IHSG daily, 2010 to Nov 2026; a level "held" if the session that reached it closed back on
the starting side; the placebo is a price at the same distance that no method names):

| Kind of level | Touches | Held | Placebo | Gap (90% interval) |
|---|---|---|---|---|
| 200-session average | 469 | 44.1% | 38.3% | +5.8 (+0.7 to +10.9) |
| Pivot R1 / S1 | 3,128 / 2,785 | 39.5% / 43.9% | 38.4% / 43.0% | +1.2, +0.9 (cover 0) |
| 50-session average | 1,012 | 43.1% | 42.6% | +0.5 (covers 0) |
| Fibonacci 38.2-78.6% | 2,582 | 42.6% | 43.3% | −0.7 (covers 0) |
| 20-session average | 1,588 | 42.5% | 43.4% | −0.9 (covers 0) |
| Confirmed swing high / low | 3,698 | 41.0% | 42.1% | −1.1 (covers 0) |
| 60-session high / low | 1,274 | 40.2% | 43.9% | −3.8 (−6.9 to −0.6) |

Only the 200-session average held more often than chance. Fibonacci, swing and pivot levels did not, and 60-session
extremes gave way more often than chance. Nine kinds were tested, so one passing at 90% is close to what luck gives.

## Why not 99%
A hit rate is bounded by how much of the move is knowable in advance. The same-day links (Asia, the last US session,
the rupiah, oil) explain about 12% of the IHSG's daily variance; the rest is local and arrives during the session. A
model that claimed 99% on history would be memorising it: the design-to-test drop above (81.8% to 72.2% in the best
bucket, with only 16 features and a fixed penalty) shows how fast that happens even when care is taken.

## What could not be tested
- Coal, palm oil and nickel: no usable free daily series (Yahoo's coal contract is flat on 10% of days and ends
  2025-12; the palm-oil and nickel tickers return nothing).
- Bank Indonesia decisions and other scheduled local events: no free dated history was loaded.
- The 08:45 call from the open: Yahoo's composite open is unreliable before 2025, so "close above the open" has too
  short a history. The earlier study (D-061) found the S&P night's sign near a coin flip from the open on 2025 data.
- Intraday information at 16:30 (the same-day rupiah, US futures): daily bars only.
- Intervals for the by-year and by-confidence hit rates; a forward test (the only proof).
- Elliott counts: the screen applies three strict rules and usually reports that no count passes. Not tested as a signal.

## Used by
Brief → IHSG call and Today in the IHSG; tool `brief.ihsg_call` (bias-reader). Beliefs updated in [[Market Theories]].
Related: [[2026-11-25 IDX Brief outlook study]] (same conclusion at 16:30 from 2022 data), [[Stochastic Models]]
(the GARCH fit the simulation uses), [[IDX]].
