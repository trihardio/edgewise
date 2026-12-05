---
type: concept
status: draft
family: Quant
aliases: ['Prediction market arbitrage', 'Polymarket vs stocks', 'Cross-market statistical arbitrage', 'Implied odds gap']
detector: edgewise.quant.crossvenue:compute (edge_table, mc_probs, reversion); page ui/src/quant/lab/CrossVenue.tsx
tags: [concept, quant, arbitrage, prediction-markets, polymarket, monte-carlo, hub]
source: claude
updated: 2026-12-05
---
# Cross-venue mispricing

## Definition
The same event can be priced in two places. A prediction market (Polymarket) sells a contract that pays 1 if "company X is
the largest in the world at the end of the month" and 0 otherwise, so its YES price is read as a probability. The stock
market prices the same event indirectly: if the companies' market caps, volatilities and correlations are known, the
chance that X is the largest follows from a model. **Cross-venue mispricing** is the gap between the two. It is
statistical arbitrage in the loose sense of [[Statistical Arbitrage]]: the bet is that the gap shrinks, with no certain
profit, because the venues differ in who trades, what they must pay, and what exactly settles the contract.

Measured as the **edge**: Polymarket YES minus the model chance, in percentage points, then **de-meaned** (its own rolling
mean taken off) and scored as a **z-score** (the rolling standard deviation as the unit). A |z| above 2.0 is the signal.

## Objective detection rule
As built in `src/edgewise/quant/crossvenue.py` (every window ends at the row it is computed for, so a signal at time t uses
nothing after t):
1. **Event.** Polymarket gamma API `events?slug=largest-company-end-of-<month>-<year>`: this month's, else the next open
   one (the page says so). YES is the outcome called "Yes" in each market of the event; markets with no price are
   placeholders and are skipped.
2. **Model chance at time t.** Market cap = last known price × latest dated shares outstanding (Yahoo). Log market caps
   run to the resolution close (16:00 New York on the event's last day) as correlated geometric Brownian motion with
   **zero expected return for every stock** (log drift −σ²/2), so the model has no view on who wins. Volatility and
   correlation come from the 60 daily log returns that were closed at t (a US close counts as known from 21:00 UTC).
   Trading time left = calendar days × 252 / 365. Winner counted per path; 200,000 paths for "now", 10,000 per hour in
   the history, drawn from one fixed seeded set of antithetic normals, so the chances sum to 1 and a line does not jitter.
3. **Edge(t)** = (Polymarket YES at t − model chance at t) × 100, with the model state taken as the latest one stamped at
   or before t.
4. **De-meaned edge** = edge − its rolling mean over 240 hourly observations; **z** = that ÷ the rolling standard
   deviation over the same 240.
5. **Signal** = the first hour in which |z| rises above 2.0. Edges whose own rolling sd is under 0.25 points are not
   scored (price-tick noise on prices near zero).
6. **Measurement.** After each signal: did |z| fall back under 1 within 6, 24 and 72 hours, and how far did the Polymarket
   price move toward the model (points, signed, before fees and spread). In-sample until 2026-07-07, out-of-sample after
   it, by date. An event whose window runs past the last data point is left out.

## Parameters
| Name | Default | Notes |
|---|---|---|
| Rolling window | 240 hourly rows | from Rassam's reference chart |
| z threshold | 2.0 | from the same reference; calm level 1.0 is mine |
| Vol and correlation window | 60 daily returns | stated in the brief |
| Drift | none (martingale) | other choices are variants below |
| Paths | 200,000 now; 10,000 per hour in history | seed 7 |
| Minimum edge sd | 0.25 points | removes tick noise |
| Split | fixed date 2026-07-07 | the 60% point of the history on the day it was built, then held |

## Variants and where schools disagree
- **Drift.** Zero expected return (used here); equal positive drift for all (changes little, it cancels in the ranking
  except through the −σ²/2 term); zero *log* drift (median path flat). A view on relative drift is a forecast, not a
  model, and is not made.
- **Volatility.** Historical 60-day (used here; noisy: a −14% day then a +31% day on Yahoo's closes moved NVIDIA's estimate to 79%, see the research note);
  GARCH or EWMA ([[Stochastic Models]]); option-implied volatility (a better forward estimate, but a free full set for all
  six was not built).
- **Joint behaviour.** Gaussian correlation (used) understates joint crashes; a t copula or bootstrap of joint daily
  returns fattens the tails, which matters for a 2% outsider.
- **Resolution.** Polymarket's event says "a consensus of credible reporting" of market cap at the close; the model uses
  Yahoo's price × shares. They can differ for companies with several share classes or a stale share count.

## Pitfalls
- **Costs are not in the edge.** Polymarket's bid-ask spread (on 2026-12-05: Apple 0.7 points, NVIDIA 0.4, Alphabet 0.2, Microsoft 0.1) and
  any fee, plus the stock hedge's costs, come off a gap of a point or two. The fee schedule was not checked for this note.
- **Model error.** A gap can be a bad volatility estimate or a missing fat tail, not a mispricing.
- **Probabilities that are not comparable.** The model's chances add to 100% over the six companies; Polymarket's add to a
  little more, and the event also lists companies the model leaves out (SpaceX, Saudi Aramco, Anthropic and "other").
- **Staleness.** The model uses the last hourly price known; Polymarket trades all weekend. A gap on Saturday is partly
  the stock market being shut.
- **Lookahead.** Daily closes are used only from 21:00 UTC of their day; shares from the latest dated figure; model states
  by the time they were known. Tests in `tests/test_crossvenue.py` break later data and check earlier rows do not move, and
  were shown to fail when the lag or the as-of join is removed. Shares are Yahoo's dated history and carry its reporting lag.
- **Thin markets.** A price of 0.05% moves in ticks of 0.05 points: any z-score there is noise.
- **Dependence.** The six edges move together (probabilities sum to about 1) and events cluster in days, so counts of
  signals overstate how many independent tests there are.

## Data required
Free and public: Polymarket gamma (`gamma-api.polymarket.com/events?slug=…`) and CLOB (`clob.polymarket.com/prices-history`
with `startTs`, `endTs` and `fidelity=60`) read with a plain client named "Edgewise", no key; Yahoo through `yfinance` for
hourly and daily prices and dated share counts. Quirks and limits are in [[Data Sources]] and the research note.

## Used by
- [[Statistical Arbitrage]]
- [[Stochastic Models]]
- [[2026-12-05 Polymarket vs stock-implied odds, measured]]
- Quant > Models > Cross-venue (`ui/src/quant/lab/CrossVenue.tsx`, routes `/api/lab/crossvenue/*`)
