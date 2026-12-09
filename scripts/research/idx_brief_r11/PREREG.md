# Round 11 pre-registration: new drivers for the IHSG next-session call

Written 2026-12-09, about 06:45 Asia/Jakarta, **before any result on 2020 or later was computed for a new driver**.
What had been run by then: `fetch.py` (downloads) and `sanity.py` (bar counts by year; no IHSG outcome is read by
either). The existing model's own test record (D-072) was known from its note. Nothing below may change after the
design run; a change would be a second specification and is not allowed.

## Question
Does any data source the model does not use yet improve the call for the next session's close (up or down against
the last close), at 08:45 Jakarta before the session (primary) or at 16:30 Jakarta the evening before (secondary)?

## Baseline (unchanged)
`src/edgewise/brief/predict.py` as committed: `features(download(), official_close())`, columns `COMPACT` (evening)
and `COMPACT + NIGHT` (morning), penalties `RIDGE`, `walk_forward` with `MIN_TRAIN` 1500 and `REFIT` 250, horizon
`next`. Design period: forecasts dated before 2020-01-01 (first forecast 2010). Test period: 2020-01-01 to the newest
session with an outcome (2026-12-07).

## Candidates
Jakarta time is UTC+7 all year. The 08:45 decision is 01:45 UTC on session date T; the 16:30 decision is 09:30 UTC on
session date D (T is the session after D).

### Full history (design 2010 to 2019, test 2020 on)
| Group | Columns | Source | The bar closes or prints (UTC) | Known in Jakarta | Rule in code |
|---|---|---|---|---|---|
| G1 Asia opening gap | `m_asia_open`: mean over Nikkei, KOSPI, TAIEX of open on T / that market's last close − 1 | Yahoo daily `Open` of `^N225`, `^KS11`, `^TWII` | Tokyo and Seoul open 00:00 on T (Seoul 01:00 on its two late-open days a year), Taipei 01:00 on T | 07:00, 07:00 (08:00), 08:00 on T: 45 minutes or more before 08:45 | only a bar dated exactly T counts; a market shut on T is left out; none open: 0 |
| G2 S&P futures after the cash close | `m_es_post` = `m_es` − `m_spx`, where `m_es` is the move of Yahoo `ES=F` daily closes over the same bars `m_spx` uses | Yahoo daily `Close` of `ES=F` | futures day ends 17:00 New York = 21:00 or 22:00 on the US date | 04:00 or 05:00 on the next day | bars dated before T (strict), as every US series in `features` |
| G3 Palm oil | `e_cpo_r5` (5-bar return, bars dated before D) and `m_cpo` (move between the bar known on the evening and the bar known by the morning) | Yahoo daily `Close` of `CPO=F` (CME USD Malaysian crude palm oil, a settlement series, from 2010-05-25) | settlement of US date U is final by 17:00 New York on U | 04:00 or 05:00 on U+1 | bars dated before D (evening) or before T (morning), strict |
| G4 Bank Indonesia policy rate | `e_bi_chg` (change in percentage points dated D, else 0) and `e_bi_chg60` (rate on D minus the rate 60 sessions earlier) | BIS daily policy-rate series `WS_CBPOL D.ID` | the decision is announced during the Jakarta afternoon of the date BIS gives (checked: 2025-09-17) | about 14:30 on D, before 16:30 | value dated on or before D |

**Amendment 1 (2026-12-09, before the design run, no IHSG outcome read).** `r11.py checks` showed the first version
of `m_es_post` has a lag-1 autocorrelation of −0.46 with itself: the futures' close-to-close move minus the cash move
equals today's after-close drift minus yesterday's, so half of it is stale. Replaced, same source and same timing, by:
`m_es_post` = ln(`ES=F` close / `^GSPC` close) on the last US date before T, minus the median of that premium on the
five US dates before it; 0 when no US session finished between the evening and the morning. The first version is not
tested.

G1 and G2 exist only at 08:45. G3 and G4 are tested at both times (their `e_` columns at 16:30; all their columns at 08:45).

### Short history (own split, reported apart, never mixed with the rows above)
| Group | Column | Source | The bar closes (UTC) | Known in Jakarta | Sessions |
|---|---|---|---|---|---|
| S1 S&P futures in Asian hours | `m_es_asia` = close of the 1h bar that starts 00:00 UTC on T / close of the last 1h bar that ends by 16:00 New York on the date of the S&P bar `m_spx` uses, − 1; 0 when there is no 00:00 UTC bar on T | LSE Data, `SP500` futures 1h (free plan: 10 years, from 2016-12-11) | 01:00 on T | 08:00 on T, 45 minutes before 08:45 | T from 2016-12-13 to 2026-12-07 |
| S2 call at 09:05 | `o_gap` = Yahoo `^JKSE` open on T / Yahoo close on D − 1 | Yahoo daily `Open` (the repo's rule: reliable from 2025-01-01; counted: equal to the prior close on 0 or 1 day a year in 2024-2026, on 26% of 2022 and 57% of 2023) | 02:00 on T (09:00 Jakarta) | 09:00 on T, so this is a 09:05 call, not an 08:45 one | T from 2025-01-02 |

Split, fixed now: the sessions of each group in date order, first 60% design, last 40% test. Model: a second
stage, `p = logistic(a + b·logit(p_base) + c·z(feature))`, `p_base` = the baseline's 08:45 walk-forward probability,
fitted with `predict._fit` (ridge 0.02) on design rows only, the feature standardised on design rows only.

### Looked at and left out before any outcome was read
- **EIDO**: already a driver (`m_eido` in `NIGHT`; `e_eido_*` were among the 64 columns searched in D-072).
- **Nikkei, KOSPI, ASX during their session at 08:45**: needs intraday bars; Yahoo keeps 730 days of hourly bars, too
  few for a design and a test. G1 uses the opening print instead.
- **ASX 200 open**: Yahoo's `^AXJO` open equals the prior close on 76% of bars in 2012-2015 and 92% in 2016-2019
  (`sanity.py`). Not an opening price. Dropped from G1.
- **Hang Seng and Shanghai open**: 08:30 Jakarta, 15 minutes before the decision. Dropped from G1 for the margin.
- **Breadth and foreign net flow at the close**: the exchange summaries on disk start 2021-11-23, and that whole
  history was already read for direction by the 2026-11-25 outlook study (28 features at 16:30, none held). A new test
  on the same sessions would be a second look without new data, which the standing rule forbids.
- **Coal**: Yahoo `MTF=F` ends 2025-12-26, so it cannot feed a live call; `NCF=F` has no data; LSE Data lists no coal.
- **Nickel**: no free daily series found (Yahoo `NI=F`, `NICKEL=F`, `JJN`: no data; LSE Data lists none).
- **Turn of the month**: already tested on the IHSG (2026-11-27 Quant anomalies on IDX, item 9: fails).
- **US macro release days, index-rebalance days, Bank Indonesia meeting days with no change**: unsigned calendar
  flags; no free dated history with a direction. By 08:45 the reaction to a US release is inside the US night.
- **Nasdaq futures**: `NQ=F` would be a second version of G2. One instrument only.

## Selection rule (design period only)
For each full-history group and each decision time it exists at:
1. Run `walk_forward` on the frame cut to rows before 2020-01-01, once with the baseline columns and once with the
   baseline columns plus the group's columns, same penalty as the baseline. Rows on or after 2020-01-01 are not loaded
   into the design run at all.
2. ΔBrier = Brier(baseline) − Brier(with the group) over design forecasts with a non-zero outcome.
3. The group **survives** if all three hold: ΔBrier > 0 over 2010-2019; ΔBrier > 0 in 2010-2014 and in 2015-2019
   separately; the 5th percentile of ΔBrier over 5,000 paired block resamples (blocks of 10 sessions, seed 7) is > 0.
4. The model for a decision time = baseline columns + the columns of every surviving group. No penalty search.
5. **If no group survives at a decision time, no new model is run on the test period for it** and its gate is
   recorded as failed with "nothing reached the test". The test period stays unread for these sources.

Short-history groups: within the design 60%, fit the second stage on the first half, score the second half. Survive
if ΔBrier > 0 there and the 5th percentile of 5,000 block resamples is > 0. A survivor is refitted on the whole
design 60% and run once on the test 40%.

## Gate (fixed by the brief of this round)
Adopt only if, on the same test days, the new model's calls beat the baseline's calls on an exact McNemar test
(two-sided p < 0.05, more baseline-wrong/new-right days than the reverse) **and** its hit rate is above always-up.
The test is read once per surviving model. Up to four gates can be read (08:45, 16:30, S1, S2), each at 0.05 with no
correction, so a single pass must be reported with that count beside it.

A full-history pass is implemented in `predict.py`. A short-history pass is reported as a forward-test candidate and
implemented only if its live value can be read at decision time from a source the app already uses (LSE Data stores a
day after it ends, so S1's live value would have to come from elsewhere).

## Checks that run with the design
- **Timing**: for every new column the script computes the UTC time its last input prints and asserts it is before the
  decision time (01:45 UTC on T, or 09:30 UTC on D).
- **Future-proof**: every source is multiplied by 1.5 after a date; new columns on or before that date must not move.
- **Shuffled dates**: each group's columns with their rows permuted (seed 7) must not survive the rule.
- **Planted signal**: the outcome is replaced by a made-up one driven by the new column; the walk-forward must find it
  (hit rate above 60%), and must not find one planted on the column of the *following* session (lookahead).

## Reported whatever happens
Design table for every group; for each model that reaches the test: n, hit rate, always-up, baseline hit rate,
McNemar counts and p, by-year rows. No result is dropped.
