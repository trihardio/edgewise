---
type: research
date: 2026-12-05
markets: [us]
status: done
tags: [research, quant, options, volatility, variance-risk-premium, gamma-scalping]
---

# Gamma scalping, measured (2026-12-05)

Built for Quant → Models → Gamma scalping after Rassam's reference picture (NVDA, one session, ten expiry lanes,
"30d lane: rebalances 43, gamma p&l $421, decay −$327, net $94"). Concept and formulas: [[Gamma scalping]].
Question: how often does a delta-hedged long straddle make money after its decay, i.e. how often does realised
volatility beat implied? Code: `src/edgewise/quant/gamma.py` (`study_daily`, `study_sessions`, `scalp`), API
`/api/lab/gamma/study`, tests `tests/test_gamma.py`. No edge is claimed anywhere below.

## Set-up
- Black-Scholes, r = q = 0, 252 sessions a year; at-the-money straddle struck at the price of the decision.
- **IV proxy: the VIX close** (S&P 500 30-day implied vol) for SPY. VIX is a variance-swap rate and sits above
  at-the-money IV by the skew: on 2026-12-04 Yahoo's SPY 31-Dec at-the-money IV read 17.1% (call) to 17.7% (put),
  VIX 21.67. So the study is also run at 0.9 × and 0.8 × VIX. Only closes known at each decision are used.
- **Daily study:** SPY daily bars (Yahoo, adjusted, 1993-01-29 to 2026-12-04) and VIX closes, joined by date
  (VIX settles 15 minutes after SPY closes). (1) One session: buy a 21-session straddle at close t, hedge,
  mark at close t+1 at the same IV (no vega P&L). (2) To expiry: the same straddle hedged at every close until it
  expires 21 sessions later (overlapping windows, so the count overstates independent evidence).
- **In-sample / out-of-sample:** windows ending before 2016-01-01 vs starting on or after; windows that cross the
  cut are in neither half.
- **Intraday study:** every SPY session Yahoo serves at 1m (20 sessions, 2026-11-06 to 2026-12-04), hedged at every
  minute (band 0), IV = the VIX close of the session before; in-sample = first 10 sessions, out-of-sample = last 10.
  The session carries a whole day's decay and never sees the overnight gap.

## Results
P&L in % of the premium paid.

| Study (SPY, IV = VIX) | n | Won | Mean | Median | In-sample won / mean | Out-of-sample won / mean |
|---|---|---|---|---|---|---|
| One session | 8,520 | 19.4% | −0.88% | −1.87% | 19.9% / −0.86% | 18.5% / −0.93% |
| To expiry, 21 sessions | 8,500 | 16.7% | −19.4% | −23.0% | 16.5% / −19.4% | 16.8% / −19.6% |

| IV paid | One session won / mean | To expiry won / mean | To expiry in-sample / out-of-sample mean |
|---|---|---|---|
| 1.0 × VIX | 19.4% / −0.88% | 16.7% / −19.4% | −19.4% / −19.6% |
| 0.9 × VIX | 23.7% / −0.53% | 27.0% / −10.3% | −10.2% / −10.9% |
| 0.8 × VIX | 28.3% / −0.04% | 41.8% / +0.96% | +1.34% / −0.00% |

- The day's move beat VIX/√252 on 19.4% of sessions (the [[Volatility Arbitrage]] note measured 82% of next-day
  moves inside it on its own window).
- **Intraday (20 SPY sessions):** realised minute volatility beat the VIX on 2 of 20 sessions. Won / mean by lane:
  1d 10% / −32.9%, 5d 15% / −5.1%, 30d 10% / −0.82%, 45d 10% / −0.55%. Halves agree (30d: −0.83% and −0.81%).
  Twenty sessions is a sign, not a rate.

## The Friday session the page opens on (NVDA, 2026-12-04, Yahoo 1m, 390 steps)
IV 61.6% (Yahoo option chain, 31-Dec at-the-money, read 2026-12-05: today's implied vol, not that session's;
checked by solving the 140 call and put mids: 63.1% and 60.2%). Breakeven 3.88% a day; delivered: close to
close 8.13% (a 7% gap down at the open), Parkinson 2.02%, the scalped steps 2.92%. Standard band (0.05):

| Lane | Rebalances | Gamma P&L | Decay | Exact | Error | After costs |
|---|---|---|---|---|---|---|
| 1d | 88 | $1,477 | −$3,069 | −$1,506 | $19.01 | −$1,702 |
| 5d | 16 | $561 | −$1,009 | −$509 | −$0.16 | −$538 |
| 30d | 3 | $223 | −$394 | −$228 | −$0.04 | −$235 |
| 45d | 3 | $181 | −$320 | −$113 | −$0.03 | −$121 |

Every lane lost: the stock moved less inside the session than the IV paid for. The reference picture's winning
day (net +$94) is a day when it did.

## Data quirks found
- Yahoo 1m: only the last 30 days, at most 8 days a request ("Only 8 days worth of 1m granularity data are allowed
  to be fetched per request"; "The requested range must be within the last 30 days"). A request with no start fails.
- Yahoo's first 1m bar of a session changed between reads on 2026-12-05: NVDA 2026-12-04 09:30 read O 140.05
  H 140.46 L 138.84 V 45.1M (the opening auction inside) once, then O 139.6488 H 139.70 L 139.58 on four later
  reads. The daily bar's open is 140.05. The page strikes at the first price as read.
- LSE Data: `lse.bars` serves 1m and up only (`TIMEFRAMES` in data/lse.py), so the 15s path in `fine_session` stays
  off until 15s is added there; LSE answers at most 5,000 rows a read, one 15s day fits.

## What this means for Rassam
Buying gamma on SPY at VIX-level IV and scalping it has lost about four times in five, in both halves of 33 years.
It wins when the vol paid is well under VIX, which is the real question: the straddle's own IV against a forecast of
realised vol ([[Volatility Estimators]], GARCH on the Models tab). The page is a teaching tool, not a signal.
