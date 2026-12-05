---
type: research
date: 2026-12-05
markets: [us, prediction-markets]
status: done
tags: [research, polymarket, cross-venue, monte-carlo, stat-arb]
---

# Polymarket vs stock-implied odds, measured (2026-12-05)

Question: does Polymarket's "largest company" market sit away from what the stocks imply, and when the gap is unusually
large, does Polymarket's price move toward the stock-implied chance? Concept: [[Cross-venue mispricing]]; method family:
[[Statistical Arbitrage]]. Built as Quant > Models > Cross-venue. **No edge is claimed**; this records what was measured.

## Protocol (fixed before the results were read)
- **Event.** `largest-company-end-of-december-2026` ("Largest Company end of December 2026?", gamma event 79041), open,
  resolves on the market cap at the close on 31 December 2026 ("a consensus of credible reporting"). Event volume
  $12.85M, started 2025-11-12. Six companies modelled: NVIDIA, Microsoft, Apple, Alphabet, Amazon, Tesla. The event also
  lists SpaceX, Saudi Aramco and Anthropic (0.05% each on the day) and an unpriced "Other" slot; the model leaves them out.
- **Model.** 200,000 correlated GBM paths of market caps to 21:00 UTC on 31 Dec, zero expected return, 60 daily returns
  for vol and correlation, price × dated shares outstanding (Yahoo). Trading time left = calendar days × 252/365.
  History: the same rules rerun every price update (14 a day) with 10,000 paths on fixed seeded normals, using only what was
  known at each moment (a daily close counts from 21:00 UTC of its day; a bar's open from its start, its close from its end).
- **Edge series.** Polymarket YES (hourly from the CLOB, 9,305 hourly rows from 2025-11-12) minus the model, de-meaned and
  z-scored on a rolling 240 rows, threshold |z| 2.0 (Rassam's reference chart; not tuned).
- **Test.** First crossing of |z| above 2.0 (edge sd at least 0.25 points: otherwise it is tick noise). Look 6, 24, 72
  hours ahead: |z| back under 1; and the Polymarket move toward the model in points. In-sample to 2026-07-07 (the 60% point
  of the history that day; fixed), out-of-sample after. Windows that run past the end are dropped. The split was not varied.

## Now (2026-12-05 13:38 UTC; the stock market is shut on Saturday, last close 4 December)
| Company | Polymarket YES | Model | Edge (points) | z |
|---|---|---|---|---|
| Apple | 96.75% | 98.04% | −1.29 | 0.3 |
| NVIDIA | 2.60% | 1.86% | +0.74 | 0.0 |
| Alphabet | 0.50% | 0.10% | +0.40 | 0.2 |
| Microsoft | 0.25% | 0.00% | +0.25 | −1.1 |
| Amazon | 0.05% | 0.00% | +0.05 | 0.0 |
| Tesla | 0.05% | 0.00% | +0.05 | −0.2 |
Polymarket's six add to 100.2%; with the three others, 100.35%. Market caps (Yahoo, price × shares): Apple $5.02tn,
Alphabet $3.51tn, NVIDIA $3.35tn, Microsoft $3.34tn, Amazon $2.75tn, Tesla $1.62tn: Apple leads the next by 43%, with
18.2 trading days left. No company is beyond |z| 2 now. The gaps are 1.3 points or less, smaller than Apple's Polymarket
spread (96.4% to 97.1% = 0.7 points) plus any fee.

## Did big gaps close? (663 first crossings in all; 519 scored after the tick-noise filter)
| Within | Sample | Events | Back under 1σ | Polymarket moved toward the model | Moved the right way |
|---|---|---|---|---|---|
| 6 h | in-sample | 338 | 19% | +0.71 ± 0.10 pp | 52% |
| 6 h | out-of-sample | 181 | 27% | +0.40 ± 0.20 pp | 50% |
| 24 h | in-sample | 338 | 54% | +1.30 ± 0.15 pp | 68% |
| 24 h | out-of-sample | 181 | 59% | +0.15 ± 0.32 pp | 54% |
| 72 h | in-sample | 338 | 89% | +1.79 ± 0.23 pp | 70% |
| 72 h | out-of-sample | 179 | 88% | +0.72 ± 0.55 pp | 53% |
(± is the naive standard error of the mean over events; events overlap in time and across companies, so it is too small.)

Extra checks on the 24-hour row, run once in a scratch script, not part of the app:
- **Scrambling the sign** of each event (same events, direction random, 5,000 draws) gives a spread of ±0.16 points
  in-sample and ±0.33 out-of-sample. In-sample +1.30 is far outside that; out-of-sample +0.15 is inside it (p about 0.65).
- **By day** (average the events of a day first): in-sample +1.28 ± 0.17 over 138 days; out-of-sample +0.67 ± 0.35 over 85
  days, about 1.9 standard errors. So out-of-sample is not clearly zero when days are the unit, and not clearly positive
  either.
- **By company**, in-sample: NVIDIA +2.28 (86), Alphabet +1.35 (97), Apple +0.84 (91), Microsoft +0.55 (39); out-of-sample:
  NVIDIA +0.87 (60), Alphabet +0.31 (43), Microsoft +0.14 (27), **Apple −0.83 (51)**.
- The largest in-sample moves (+9 to +12 points) came on 2026-05-06 (Alphabet at about 40% on Polymarket) and in February
  (NVIDIA near 45%): tight races with large swings. The out-of-sample half is not calm either: Polymarket had NVIDIA between
  55% and 80% on the first of each month from June to October, 55% against Apple's 44% on 1 November and 6% against 93% on 1 December, so it holds one
  regime change (and NVIDIA's 20 to 23 November move). Apple's −0.83 sits in that flip.

## Reading it
- "Back under 1σ" rises with the window and is similar in and out of sample, but it is easy for a rolling z-score (the
  window re-centres), so it says little.
- The Polymarket move toward the model was clearly positive in-sample and shrank by about nine tenths at 24 hours
  out-of-sample, with a wide error. Taken by itself that is the usual look of a result that does not hold; the by-day
  figure leaves some room. Either way, **the move is before fees and spread**, and one out-of-sample point is about the
  size of Apple's Polymarket spread today.
- This is one event, one year, one model design (nothing was tuned), and a period dominated by an Apple lead. It says
  nothing about other months' events or other questions on Polymarket.

## Not verified
- **NVIDIA's volatility.** The 60-day estimate is 78.6% (the others 20% to 51%) because Yahoo's closes show 145.98 →
  125.53 (−14%) on 2026-11-20 then 165.05 (+31%) on 2026-11-23, an opening gap that the hourly bars repeat (Friday's last hourly close 125.79, Monday's first 169.99). Polymarket's NVIDIA price jumped from 2.9% on 22 November to 23.8% by 15:00 UTC on 23 November, so the move is real in at
  least one independent source. I did not check a second stock-price source for the size.
- **Market caps.** Price × Yahoo shares, not companiesmarketcap or another "consensus"; the event settles on credible
  reporting. Share counts use Yahoo's dated history (patchy: NVIDIA has seven dated figures since November 2025) with its reporting lag.
- **Polymarket's `p`.** The history's price at each hour matches the one-minute series at the same instant (checked on
  23 Nov), but whether it is a midpoint or a last trade is not stated by the API. Fees: schedule not checked.
- **The event's other companies** (SpaceX and the rest) are left out of the model; at 0.05% each it changes nothing.
- Not run: other months' events, other horizons, a bootstrap that respects overlap, intraday Polymarket data finer than
  one hour.

## Data quirks found (also for [[Data Sources]])
- `prices-history` with `interval=max` returns only the last ~30 days unless `fidelity` is 720 or more; hourly history needs
  `startTs`/`endTs` windows, and a 30-day window is refused (HTTP 400, "interval is too long"). 14-day windows work.
- A window's response can carry an extra point stamped with today's time; it is dropped by keeping only points inside
  the window.
- Gamma sends `outcomes`, `outcomePrices` and `clobTokenIds` as JSON text. YES is found by the name "Yes", not by position.
  Unfunded placeholder markets ("Company C") have no price or token.
- Cold start is about 18 s (174 history requests, 8 in parallel, six Yahoo downloads, about 5,800 model states);
  later calls come from caches.

## Decision
Keep the page as a read-only monitor. Do not trade the gap: the in-sample result did not hold up out-of-sample at the
sizes that matter, costs are not in it, and the one event is nearly settled. The test period is now spent; a fresh read
needs a new event (January 2027 is open) judged forward only.
