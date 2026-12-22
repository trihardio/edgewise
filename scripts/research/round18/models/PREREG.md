# Models lab, round 18: rules written before any range or sizing result

Written 2026-12-22 after the live logs were scored (live.json) and before any volatility candidate or overlay was run.
Not rerun: direction searches (spent), refits (January 2027), the conformal choice (D-183).

## Windows
- Ranges, crypto: Table C marks 2024-01 to 2026-10 spent for the range (D-132, D-179, D-183 look 2). IHSG 2020-26 range
  coverage was read twice. So **no test look for ranges**: design only, then shadow.
- Sizing: volatility-managed exposure of BTC, ETH, the IHSG and the Flow Book is in no Table C row. The prices and the
  book's own 2024-26 returns have been read by other work, so a look there is new for the overlay but contaminated.
- Every file is read with a filter that stops at the seal (crypto 2024-01-01, IHSG 2020-01-01).

## Part A. Range forecasts (design crypto 2021-01 to 2023-12, IHSG 2010-01 to 2019-12)
Same recipe for every candidate: a scale from past data (log-linear fit, refit each quarter on earlier rows only), the
10% and 90% quantiles of scaled past moves over the last 365 days (IHSG 250 sessions), then the live conformal step
(quantile tracking, eta 0.1 daily, 0.03 hourly). Only the inputs change.

| Code | Crypto (1h bars) | IHSG (daily high, low, close; the cached index file has no open) |
|---|---|---|
| C0 | today's model: HAR (daily: close-to-close realised variance 1, 7, 30 days; hourly: Parkinson 1, 6, 24, 168 h) + clock | today's band: ATR(14)-scaled quantiles |
| C1 | EWMA of the same variance, no fit (daily decay 0.94; hourly half-life 24 h) | EWMA 0.94 of Parkinson variance |
| C2 | HAR on Parkinson (hourly: on squared close-to-close returns) | HAR on Parkinson, 1, 5, 22 sessions + weekday |
| C3 | HAR on Garman-Klass | C2 + last night's VIX close (US date before the session) |
| C4 | C0 + log DVOL (from 2021-03-24, so judged on 2022-2023 against C0 on the same rows) | not available |
| C5 | C0 + downside semivariance share (daily 1, 7; hourly 24, 168) | C2 + signed return / vol of the last session |
| C6 | equal-weight log average of C0, C1, C2, C3 scales | equal-weight log average of C0, C1, C2, C3 scales |

Targets: BTC next-day close, high, low; ETH next-day close; BTC close 1 and 4 hours ahead; IHSG low and high both inside.
Score: Winkler interval score (80%) of the conformal band, pinball beside it. **A candidate wins a target** if, against
C0: at least 2% better on odd calendar quarters, better on even quarters, block-bootstrap one-sided p (20-day blocks)
below 0.05 / 6 on all design rows, and coverage within 2 points of 80%. Winners become shadow challengers.

## Part B. Sizing with the forecast
Exposure w = min(cap, median of the last 365 days' forecasts / forecast), known at the close, traded at the next open
or close, moved only when it differs from the held weight by over 10%. Cap 1.5 for perps and the book, 1.0 for the IHSG.
- Assets: long BTC perp, long ETH perp (real funding, 0.05% + 2 bps a side), IHSG as an index proxy (0.15% buy, 0.25%
  sell, 0.10% slippage a side, cash earns nothing), the Flow Book as frozen (its own costs on scaled weights).
- Forecasters: **T30** trailing 30-day (IHSG 22-session) close-to-close volatility = the simple control; **T7** (5
  sessions); **M** the best Part A daily model (for the book: M of BTC, and T30 of the book's own returns); **DV** DVOL.
- Base: constant exposure equal to the overlay's mean exposure (so a lower drawdown from holding less earns nothing).
- **Pass on design:** Sharpe up by 0.15, or drawdown down a fifth with return kept (at least 95%), against the base; the
  same against T30 for M and DV (else the simple rule wins); same sign on odd and even quarters; alive at 2x costs.
- Design: BTC, ETH 2020-09 to 2023-12 (forecast needs a warm-up), book 2021-09 on, IHSG 2010-2019.
- At most two finalists, one look each at 2024-01 to 2026-10 (crypto) or 2020-01 to 2026-11 (IHSG), same bar.
- Placebo: 500 circular shifts of the weight path; a pass must beat their 95th percentile Sharpe.

Versions planned: Part A 6 candidates x 7 targets; Part B 4 assets x up to 4 forecasters.

## Amendment 1 (2026-12-22, after ranges.csv, before any sizing run)
- No Part A candidate won, so no crypto or IHSG range look exists to ask for. M in Part B = C6, the blend: it had the
  largest close-band gain for BTC (+0.92%) and the largest for the IHSG (+0.38%); on ETH it was level (+0.04%).
- C6 starts 2021-01 and its median needs 60 days, so the crypto window is 2021-03-01 to 2023-12-31 for every forecaster
  (DV 2021-06-01 on, against its own base). The IHSG trades at the next session's close: the cached file has no open.
