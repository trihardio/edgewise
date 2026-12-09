---
type: backtest
strategy: "IDX brief: IHSG call, next-session range, picks"
symbols: [IDX:COMPOSITE]
timeframe: 1d
period: 2004-01-02 → 2026-12-08 (forecasts from 2010; test from 2020-01-01; saved briefs 2026-11-20 → 2026-12-08)
engine: walk-forward logistic regression, exact McNemar test, the brief's own pick simulator
verdict: partial
tags: [backtest, idx, ihsg, brief, prediction]
source: claude
updated: 2026-12-09
---
# 2026-12-09 IDX brief backtest

**Verdict.** The brief's 08:45 call for the next close is right 59.1% of the time over 1,671 sessions since 2020,
against 52.2% for always saying up. One new driver passed a test that was written down before it was run: the
opening gap of Tokyo, Seoul and Taipei on the morning of the call lifts that to 61.3% on the same days. Nothing else
improved it, nothing known at 16:30 calls the next day, and the picks simulator still loses after costs. The saved
briefs are too few to judge: 12 have an outcome.

Asked by Rassam: backtest the IDX brief with every tool, knowledge note and confluence, and make it predict tomorrow
as accurately as possible. This note follows [[2026-11-26 IHSG direction model]] (D-072 in [[Decision Log]]) and
[[2026-11-25 IDX Brief outlook study]].

Reproduce, from the repo root, in this order:

```
.venv/bin/python scripts/research/idx_brief_r11/fetch.py
.venv/bin/python scripts/research/idx_brief_r11/sanity.py
.venv/bin/python scripts/research/idx_brief_r11/r11.py checks
.venv/bin/python scripts/research/idx_brief_r11/r11.py design
.venv/bin/python scripts/research/idx_brief_r11/r11.py test        # refuses to run twice
.venv/bin/python scripts/research/idx_brief_r11/measure.py refresh | scorecard | picks | aslive
```

The rules of the new-driver test are in `scripts/research/idx_brief_r11/PREREG.md`. Every number below comes from
one of these scripts; its output file sits in the same folder.

## 1. The saved briefs against what happened next
Source: `measure.py scorecard`. Prices are the exchange's own composite figures, as the brief uses.

Thirteen briefs are on disk (2026-11-20 to 2026-12-08). Twelve have a next session. Seven were written before the
next session opened; the other six were rebuilt later, so they are replays and not forecasts. The model's
probabilities are **not saved** with a brief: the two columns below are the D-072 model recomputed for that date.

| Brief | Written before the next open | Bias printed | 16:30 chance of up | 08:45 chance of up | Next session | Inside 80% band | Inside 50% band |
|---|---|---|---|---|---|---|---|
| 2026-11-20 | no | Bearish, volatile | 55% | 18% | +1.35% | yes | no |
| 2026-11-23 | no | Mixed, volatile | 56% | 92% | +0.49% | yes | no |
| 2026-11-24 | no | Mixed, volatile | 43% | 23% | −0.84% | yes | yes |
| 2026-11-25 | no | Mixed, volatile | 54% | 60% | +0.86% | yes | no |
| 2026-11-26 | yes | Mixed, volatile | 53% | 41% | +1.84% | yes | no |
| 2026-11-27 | yes | Mixed, volatile | 53% | 62% | +1.05% | yes | yes |
| 2026-11-30 | yes | Mixed, volatile | 50.0% (no lean; scored as down) | 55% | +1.52% | yes | yes |
| 2026-12-01 | no | Mixed, volatile | 55% | 69% | −0.76% | yes | yes |
| 2026-12-02 | no | Mixed, volatile | 49.5% | 45% | −0.39% | yes | yes |
| 2026-12-03 | yes | Mixed, volatile | 50.2% | 43% | −0.05% | yes | yes |
| 2026-12-04 | yes | Mixed, volatile | 54% | 49.9% | −0.97% | yes | yes |
| 2026-12-07 | yes | Mixed, volatile | 53% | 39% | −0.10% | yes | yes |
| 2026-12-08 | yes | Mixed, volatile | 54% | 55% | not yet | | |

| What | Count |
|---|---|
| Sessions with an outcome | 12 (6 up, 6 down) |
| 80% band held (low and high both inside) | 12 of 12 |
| 50% band held | 8 of 12 |
| 08:45 model on the right side | 9 of 12 |
| 16:30 model on the right side | 7 of 12 |
| Intraday picks listed in the seven forward briefs | 33, none with its entry on, so none was a trade |
| Swing picks listed in the seven forward briefs | 69, 3 with the entry on (AYAM, DEWI, POLA) |
| Swing trades closed | 0 of 3 (60-session plans; at the 2026-12-08 close they stood at +0.64R, −0.06R and +0.03R before costs) |

The brief itself prints no up-or-down call: its bias line read "Mixed, volatile" on 12 of 13 days. Twelve sessions
prove nothing in either direction: a coin gets 9 or more of 12 right about 7% of the time. The picks have no result
yet. The two replayed briefs of 20 and 23 November carried 12 picks under the older ranking rules; they are replays
and are not counted.

## 2. The existing model, refreshed
Source: `measure.py refresh`. The model is the one frozen on 2026-11-26, with its columns pinned in `r11.py`. Test
period 2020-01-02 to 2026-12-07 (the last session with an outcome). Nothing was chosen here.

| Decision time | Horizon | Calls | Hit rate | Always up | Monte Carlo range | Edge over the base |
|---|---|---|---|---|---|---|
| 16:30 | Next session | 1,671 | 53.0% | 52.2% | 51.0 to 54.9% | +0.7 (0.0 to +1.4) |
| 16:30 | Session after | 1,670 | 52.6% | 52.2% | 50.7 to 54.6% | +0.4 (−0.1 to +1.0) |
| 16:30 | 5 sessions | 334 | 54.2% | 54.2% | 49.7 to 58.7% | 0.0 (−0.9 to +0.9) |
| **08:45** | **Next session** | 1,671 | **59.1%** | 52.2% | 57.2 to 60.9% | **+6.8 (+4.5 to +9.1)** |
| 08:45 | Session after | 1,670 | 52.9% | 52.2% | 51.0 to 54.9% | +0.7 (−0.6 to +2.1) |
| 08:45 | 5 sessions | 334 | 57.2% | 54.2% | 52.7 to 61.7% | +3.0 (−0.3 to +6.3) |

Cut at the freeze date the same run gives 1,662 calls, 59.0% at 08:45 and 52.9% at 16:30: the D-072 figures,
reproduced. **The nine sessions since the freeze** (outcomes of 25 November to 8 December): 08:45 right on 7,
16:30 right on 5, 4 up days. Nine sessions cannot move the verdict.

The 08:45 next-session call by year: 62%, 57%, 60%, 57%, 56%, 61%, 61% (2020 to 2026), above always-up every year.
By confidence: at least 55% sure 1,180 days, 61.7%; 60% sure 767 days, 63.5%; 65% sure 456 days, 68.9%; 70% sure
248 days, 72.2%. Days that moved 2% or more: 113, called 64.6%.

## 3. One pre-registered look at new drivers
### What was tried
`PREREG.md` was written before any result on 2020 or later existed for a new driver. It fixed the candidates, the
time each value is public in Jakarta, the design period (2010 to 2019), the survival rule and the gate.

| Group | What it is | Source | Public in Jakarta |
|---|---|---|---|
| G1 Asia opening gap | mean opening gap of Nikkei, KOSPI and TAIEX on the morning of the call | Yahoo daily opens | 07:00 to 08:00 |
| G2 S&P futures after the cash close | futures' premium over the cash index, against its 5-day median | Yahoo `ES=F` | 04:00 or 05:00 |
| G3 Palm oil | 5-day move and overnight move of CME palm oil | Yahoo `CPO=F`, from 2010-05 | 04:00 or 05:00 next day |
| G4 Bank Indonesia rate | change on the day, change over 60 sessions | BIS daily policy rate | about 14:30 on the day |
| S1 S&P futures in Asian hours (short history) | futures at 08:00 Jakarta against the US cash close | LSE Data 1h bars, 10 years | 08:00 |
| S2 Call at 09:05 (short history) | the IHSG's own opening gap | Yahoo `^JKSE` open, 2025 on | 09:00 |

Left out before any outcome was read, with the reason: EIDO (already a driver); Asian indexes during their session
(no intraday history beyond 730 days); the ASX open (Yahoo's value is the prior close on 76% to 92% of bars in
2012-2019); Hang Seng and Shanghai opens (08:30, too close to 08:45); breadth and foreign flow (their whole history,
from 2021-11, was already read for direction by the outlook study); coal (Yahoo's series ends 2025-12-26); nickel (no
free series); turn of the month (already failed on the IHSG, 2026-11-27 anomalies note); unsigned calendar days.

One amendment was made before the design run and is logged in `PREREG.md`: the first version of G2 was half stale
(lag-1 autocorrelation −0.46 with itself), so it was redefined with the same source and timing.

### Design period, 2010 to 2019 (`r11.py design`)
A group survives if it lowers the Brier score over the decade, in each half, and in the 5th percentile of 5,000
block resamples.

| Time | Group | Forecasts | Brier gain | 2010-14 | 2015-19 | 5th percentile | Hit rate | Survives |
|---|---|---|---|---|---|---|---|---|
| 08:45 | G1 Asia opening gap | 2,389 | +0.00540 | +0.00721 | +0.00365 | +0.00381 | 63.3% → 64.8% | **yes** |
| 08:45 | G2 S&P futures after the close | 2,389 | −0.00013 | −0.00025 | −0.00001 | −0.00024 | 63.3% → 63.3% | no |
| 08:45 | G3 Palm oil | 2,389 | +0.00003 | +0.00010 | −0.00004 | −0.00020 | 63.3% → 63.3% | no |
| 08:45 | G4 Bank Indonesia rate | 2,389 | −0.00006 | +0.00003 | −0.00015 | −0.00017 | 63.3% → 63.4% | no |
| 16:30 | G3 Palm oil | 2,389 | +0.00003 | +0.00013 | −0.00006 | −0.00015 | 55.0% → 55.0% | no |
| 16:30 | G4 Bank Indonesia rate | 2,389 | −0.00004 | +0.00003 | −0.00012 | −0.00011 | 55.0% → 55.0% | no |

| Short-history group | Design sessions (first 60%) | Scored on | Brier gain | 5th percentile | Hit rate | Survives |
|---|---|---|---|---|---|---|
| S1 S&P futures in Asian hours | 1,444 of 2,407 (2016-12 to 2022-11) | its second half, 722 | +0.00870 | +0.00441 | 60.4% → 64.3% | **yes** |
| S2 Call at 09:05 | 276 of 461 (2024-12 to 2026-03) | its second half, 138 | +0.00703 | −0.01049 | 62.3% → 63.0% | no |

### The test, read once (`r11.py test`)
Gate: on the same test days the new model must beat the old one on an exact McNemar test (p < 0.05) and beat
always-up.

| Model | Test days | Hit rate | Old model | Always up | Old wrong, new right | Old right, new wrong | p | Gate |
|---|---|---|---|---|---|---|---|---|
| 08:45 with G1 Asia opening gap | 1,671 (2020-01 to 2026-12) | **61.3%** | 59.1% | 52.2% | 131 | 94 | **0.016** | **pass** |
| 16:30 | not read | | | | | | | fail: nothing survived the design period |
| S1 S&P futures in Asian hours | 963 (2022-11-23 to 2026-12-04) | 58.5% | 57.9% | 51.6% | 93 | 88 | 0.77 | fail |
| S2 Call at 09:05 | not read | | | | | | | fail: did not survive its design sessions |

The 08:45 model with the Asian opening gap, by year:

| Year | Days | With the gap | Without | Always up |
|---|---|---|---|---|
| 2020 | 242 | 62.8% | 62.4% | 52.9% |
| 2021 | 247 | 61.1% | 56.7% | 53.0% |
| 2022 | 246 | 64.6% | 59.8% | 52.0% |
| 2023 | 239 | 61.9% | 57.3% | 55.2% |
| 2024 | 237 | 57.8% | 55.7% | 51.1% |
| 2025 | 236 | 61.4% | 61.0% | 55.9% |
| 2026 | 224 | 58.9% | 60.7% | 45.1% |

**How far to trust the pass.**
- Four gates were written down and two were read. A p of 0.016 stays under 0.05 when doubled for the two that were
  read (0.032) and does not when multiplied by all four (0.065).
- The gain is 2.2 points, better in six of seven years and worse in 2026.
- The gap is not independent news: over 2010-2019 it moves with the S&P 500's night (correlation 0.77). It is a later
  and wider reading of the same night, plus whatever arrived after the US close.
- In the nine sessions since the freeze the model with the gap was right on 5 and the one without on 7. Nine
  sessions say nothing.
- Described after the read, with no choice made from it: the model with the gap is at least 70% sure on 386 days (23%
  of the test) and right on 72.0% of them; the old model was that sure on 248 days (15%), right on 72.2%. Days that
  moved 2% or more: 68.1% against 64.6%. Monte Carlo range of the hit rate 59.3 to 63.2%.

### Checks that ran before the design (`r11.py checks`)
- **Timing.** For every new column the script computes the UTC time its last input prints and asserts it is before
  the decision. Smallest margins: Asia opening gap 45 minutes, futures after the close 3 h 45 min, palm oil 3 h 45 min
  (11 h 30 min at 16:30), Bank Indonesia 1 h 30 min, futures in Asian hours 45 minutes, the IHSG open 5 minutes before
  a 09:05 call.
- **Future-proof.** Every source was multiplied by a different random factor on each bar after three cut dates
  (2020-09-16, 2025-04-11, 2026-09-16). No column moved on or before the cut; later rows did.
- **Shuffled dates.** With a group's rows permuted, no group survived the rule (Brier change −0.00031 to +0.00026).
- **Planted signal.** A made-up outcome driven by the column was found (hit 67% to 70% on 1,095 to 2,387 days), and
  one planted on the next session's value was not (52% to 53%) for the three columns that do not overlap in time.
  Two columns overlap by construction (5-day palm oil, 60-session rate change) and predict their own next value; for
  those the future-proof check is the lookahead test. The rate-change-on-the-day column is non-zero on 32 design days,
  too few to assert a hit rate; its figure (56%) is printed only.

## 4. What changed in the app
The gate passed for one model, so `src/edgewise/brief/predict.py` now adds `m_asia_open` to the **08:45
next-session model only**. The app's column equals the research column on every row, and the app's own walk-forward
gives the same 61.3% on 1,671 days. The 16:30 models and the other two horizons are untouched (08:45 session-after:
52.9%, unchanged).

- `download()` keeps the opens of `^N225`, `^KS11`, `^TWII`, and treats a cache written before 08:20 Jakarta as stale
  once it is 08:20.
- `finished()` hides an opening print until 08:20 Jakarta on its date.
- `asia_open_in()` says whether the gap can be trusted: at least one of the three markets has printed, and each
  that has also has its close of the weekday before. Until then the 08:45 row is the old model with its own record,
  and the what-if table for the US night is shown; once the opens are in, the row is the new model and that table is
  dropped.
- Tests: three added to `tests/test_brief_predict.py` (timing of the open, a market shut on the day, a hole in the
  closes, which model owns the column, a planted signal found, tomorrow's opens not found, the call switching models).

Not done, and needed before it shows correctly: the running API still has the old code until `make api-reload`; the
Call screen's label list (`ui/src/brief/Call.tsx`) has no name for `m_asia_open`, so the chip would read the raw key;
a Decision Log entry.

## 5. A fault found in the live data
On 2026-12-09 at 06:02 and 06:54 Jakarta, Yahoo's daily endpoint returned **no close for the session of 8 December on
all six Asian indexes** the model reads, although those sessions had finished the afternoon before and the brief
built at 18:29 on 8 December had the Nikkei's close. The saved briefs show the same pattern on earlier days (a
brief built after Tokyo's midnight carries the Nikkei bar of the day before). Past bars are complete, so backtests are
not affected; the live call is:

- **The existing model** reads "no Asian news" (`e_asia_r1` = 0) for the newest session whenever its cache was
  refreshed in those hours, which includes the morning. Measured (`measure.py aslive`): with those two inputs blanked
  on every forecast row, the 08:45 model scores 58.5% instead of 59.1% over the same 1,671 days, and 227 of its calls
  differ. The cost is small and not significant (p = 0.60), but the call shown is not the call that was backtested.
- **The new column** needs yesterday's close as its base. `download()` now keeps the finished values already saved
  for the last seven rows when Yahoo's fresh answer has a hole, and `asia_open_in()` refuses a gap measured from an
  older close. If no download happened between the Asian closes and their midnight, the gap is not used that morning.
- **Seen at 07:06 Jakarta, six minutes after Tokyo and Seoul opened:** the Nikkei's and the KOSPI's bars of
  8 December had lost their open as well, and no bar of 9 December was served yet. Sydney, open since 06:00, had its
  bar of 9 December with an open by 06:39.
- **Seen later the same morning** (`feed_watch.py`, output in `scripts/research/idx_brief_r11/feed_watch_out.txt`):
  at 07:25 the Nikkei and the KOSPI had their bar of 9 December with an open; at 08:22 the TAIEX had too, and the
  bars of 8 December were still empty; at 08:40 the bars of 8 December were back, complete, on all six indexes. The
  Nikkei's open of 9 December read the same at 07:25, 08:22 and 08:40, and its restored close of 8 December equals the
  one the brief saved the evening before.
- **What that means.** The three opens are public by 08:22, as the code assumes. Yesterday's closes came back between
  08:22 and 08:40, so a download at 08:20 gets the opens without their base, and the cache then counts as fresh for
  three hours. The gap is used that morning only if the closes were saved the evening before. This is one morning:
  moving the 08:20 refresh later (08:40) is a change to decide after more mornings are recorded. One morning with
  `asia_open_in` true has been seen: 9 Dec 2026 at 08:29 Jakarta on the running API, after the reload. Yahoo still had no
  8 December bar for the three markets, so the closes came from the evening cache (Nikkei 60,012.3, KOSPI 5,328.4, TAIEX
  38,976.8). Gaps −0.76%, −1.64%, −0.57%; the 08:45 row read 31.2% up against 55.2% up without the opens at 07:18. It
  depends on that evening cache: a morning after the app was shut all evening keeps the old model. One call, unscored,
  so the column is tested on history and has no live record ([[Decision Log]] D-179).

## 6. The picks simulator as it stands
Source: `measure.py picks` (`brief/backtest.py`, nothing written to `data/`). Exchange summaries, 982 stocks,
2021-11-23 to 2026-12-08. Costs: buy 0.15%, sell 0.25%, one tick of slippage each way. In-sample 2022-06-01 to
2025-05-31 (718 sessions), out of sample 2025-06-01 to 2026-12-08 (369 sessions).

| Kind | Period | Costs | Trades | Win rate | Average | Expectancy | Profit factor |
|---|---|---|---|---|---|---|---|
| Intraday | in-sample | base | 3,515 | 24.7% | −1.46% | −0.47R | 0.22 |
| Intraday | out of sample | base | 1,841 | 27.9% | −1.39% | −0.33R | 0.34 |
| Intraday | out of sample | fees only | 1,841 | 38.6% | −0.59% | −0.16R | 0.62 |
| Intraday | out of sample | double | 1,841 | 17.4% | −2.58% | −0.56R | 0.16 |
| Swing | in-sample | base | 1,984 | 30.9% | −1.60% | −0.40R | 0.45 |
| Swing | out of sample | base | 919 | 34.7% | −1.60% | −0.34R | 0.54 |
| Swing | out of sample | fees only | 919 | 36.7% | −1.02% | −0.23R | 0.67 |
| Swing | out of sample | double | 919 | 30.7% | −2.56% | −0.51R | 0.38 |

Both kinds fail every gate in `config/risk.yaml` except the trade count. The index figures from the same run: the 80%
band held 78.8% in-sample and 82.9% out of sample (the 50% band 50.2% and 52.6%); following the sign of the S&P 500's
night was right 57.5% in-sample and 61.3% out of sample (266 sessions).

**This simulator no longer tests what the brief shows.** It replays the older ranking rules (`weak_close_flow`,
`priority_flow`). The saved briefs list picks from the Screener's strategies (`pick_rules.source` = `screener`), and
those are scored only by the live record in section 1.

## Data checks (`sanity.py`)
| Series | Finding |
|---|---|
| `^N225`, `^KS11`, `^TWII` opens | never zero; equal to the prior close on 0 to 6 bars per four years; used |
| `^AXJO` open | equal to the prior close on 76% (2012-15), 92% (2016-19), 33% (2020-23), 92% (2024-26) of bars; dropped |
| `ES=F`, `NQ=F` closes | no zero or flat bars; 0 to 19 unchanged closes per four years; 0 to 7 spike-and-back days per four years (7 and 6 in 2008-11) |
| `CPO=F` (palm oil) | a settlement-only series (open = high = low = close on 70% of bars in 2010-11 and 97% to 99% since), close unchanged on 4% to 10% of days; close-to-close use only |
| `MTF=F` (coal) | settlement-only, ends 2025-12-26; not usable for a live call |
| LSE Data `SP500` 1h | 58,972 bars, no zero-volume bar; a 00:00 UTC bar on all but 0 to 2 weekdays a year; 17 hourly moves over 3%, 15 in 2020 (the 14 printed are all March 2020) and 2 in 2025 |
| BIS policy rate | 90 changes since 2005, 32 in 2010-2019; published weekly (ended 2026-11-30 on 2026-12-09), so it would lag a live call |
| Yahoo `^JKSE` open | equal to the prior close on 26% of 2022 bars and 57% of 2023 bars, on 0 or 1 bar a year in 2024-2026 |
| `^KS11` 2024-2026 | 11 spike-and-back days (a 4% move, three quarters undone next day) against 0 to 3 in earlier blocks; not checked against a second source |

## What was not tested and why
- **The Asian opening gap on a live morning.** See section 5: the feed was recorded on one morning, on which
  yesterday's closes were missing until after 08:22. Whether Yahoo's live open equals the open it stores days later
  is unverified (it was stable within the morning).
- **The Asian opening gap at the other horizons and at 16:30.** It does not exist at 16:30, and the session-after
  and 5-session models were not part of the registered test, so they were left alone.
- **Breadth and foreign flow at the close.** Their history starts 2021-11 and was already read for direction; a
  second look at the same sessions is not a test.
- **Coal and nickel.** No free series that reaches today. LSE Data's free plan lists neither.
- **S&P futures at 08:00 before 2016-12.** LSE Data's free plan keeps ten years. On the 963 test sessions it has, the
  column added nothing (p = 0.77), although it looked good on its design sessions.
- **A 09:05 call.** 461 sessions since 2025; it did not survive its 138 scored design sessions, so its test was not read.
- **Bank Indonesia meeting days with no change, US release days, index-rebalance days.** Unsigned calendar flags with
  no free dated history; the reaction to a US release is already inside the US night.
- **The Screener's picks as a backtest.** Section 6 runs the brief's simulator as it stands, by instruction; no new
  pick rule was searched.
- **Intervals for the by-year rows, and a forward test.** A forward test is the only proof; the model's probabilities
  should be saved with each brief so that the next scorecard reads calls that were made, not recomputed ones.
