---
type: concept
status: draft
family: Quant
aliases: ['VIX', 'Cboe Volatility Index', 'Fear gauge', 'VVIX', 'VIX term structure', 'VIX handle', 'Variance risk premium']
detector: edgewise.quant.vix (Quant → Volatility); edgewise.brief.build.vix_view (IDX Brief)
tags: [concept, quant, volatility, options, us, idx]
source: claude
updated: 2026-11-25
---
# VIX

## Definition
The Cboe Volatility Index: the market's price for S&P 500 volatility over the next 30 days, in annualised percent,
computed from S&P 500 (SPX) option prices. Cboe: "a leading measure of market expectations of near-term volatility
conveyed by S&P 500 Index (SPX) option prices", introduced 1993 (cboe.com/tradable-products/vix, read 2026-11-25).

## How it is calculated (Cboe methodology white paper, read 2026-11-25)
- Options: AM-settled SPX (third Friday) and PM-settled weekly SPXW with "more than 23 days and less than 37 days" to
  expiry: a near and a next term that bracket 30 days.
- For each term: forward F from put-call parity; K₀ = first strike at or below F; out-of-the-money puts below K₀ and
  calls above, both at K₀; prices are bid/ask **midpoints**, only options with a **non-zero bid**.
- σ² = (2/T) Σ (ΔK_i/K_i²) e^{RT} Q(K_i) − (1/T)(F/K₀ − 1)². This is a log-contract replication: see
  [[Itô's Lemma]], application 4. It prices *variance*, weighting each strike by 1/K², so cheap far-OTM puts matter.
- The two terms are interpolated to a constant 30 days (time in minutes; the worked example uses 43,200 = minutes in
  30 days and 525,600 = minutes in a year). VIX = 100 × √σ²₃₀.
- Computed 2:15–8:25 a.m. and 8:30 a.m.–3:15 p.m. CT. VIX futures/options settle on a **Special Opening Quotation
  (SOQ)** on expiry morning (usually a Wednesday), from a single SPX expiry 30 days out, with a strike range Cboe
  announces in advance, not the zero-bid rule.
- Not tradable itself. VIX futures (CFE, since 2004; weeklys since 2015) and VIX options (on the SOQ) are; they price
  the *future* VIX, so they trade at a discount to spot in calm markets (contango) and roll down toward it.

## What to read off it
| Reading | Formula | Today (2026-11-24 close) |
|---|---|---|
| 1-day S&P 1-σ move | S × VIX/100/√252 | ±120 pts (1.66%) |
| 1-day Nasdaq 100 move | NDX × VXN/100/√252 | ±601 pts (2.29%) |
| Term structure | VIX / VIX3M | 1.035: backwardation (1-month fear above 3-month) |
| Vol of vol | VVIX (VIX of VIX options) | 114 |
| Tail demand | SKEW | 139 |
| Very short term | VIX9D, VIX1D | 26.7, 23.8 |

## Measured on 1990-01-02 → 2026-11-24 (Yahoo daily closes; `edgewise.quant.vix.stats`)
**Relationship checks (Cboe's own claims re-measured):**
- VIX and S&P moved the *same* way on **21.7%** of days (Cboe: ~20%; 11.0% up/up, 10.7% down/down vs Cboe's
  10.5% / 10.3%). "VIX is broken" days are normal.
- Correlation of VIX with the next month's realised vol **0.72**, with the previous month's **0.86**
  (SqueezeMetrics quotes Cboe's 0.75 / 0.85). The VIX describes the recent past better than it forecasts.
- Variance risk premium: VIX above the next 21 sessions' realised vol on **85.2%** of days, by **4.0 points** on
  average (median 4.7). 82% of next-day moves fell inside VIX/√252 (normal: 68%).
- Mean reversion: AR(1) on log VIX gives θ = 0.020/day, **half-life ≈ 34 sessions**; long-run level ≈ 18
  (geometric mean 18.3, median 17.6).

**The handle table (S&P 500 over the next 21 sessions, by the VIX's whole-number handle):**

| Handle | Mood (cheat sheet) | Days | Share | Realised vol after | Median 21d return | Down | Worst 5% | VIX change |
|---|---|---|---|---|---|---|---|---|
| <12 | very calm | 801 | 8.6% | 8.6 | +1.1% | 32% | −3.5% | +1.4 |
| 12–15 | ultra-calm | 2,808 | 30.3% | 10.9 | +1.0% | 36% | −4.5% | +1.1 |
| 16–19 | mild concern | 2,235 | 24.1% | 13.5 | +1.3% | 37% | −6.7% | +0.5 |
| 20–25 | alert zone | 2,064 | 22.3% | 18.1 | +1.2% | 40% | −8.5% | −0.1 |
| 26–35 | high anxiety | 1,046 | 11.3% | 23.5 | +2.7% | 31% | −7.6% | −2.8 |
| 35+ | panic | 318 | 3.4% | 40.4 | +3.9% | 33% | −15.1% | −6.8 |

Verdict on the "VIX Handle Range Cheat Sheet": the moods match the volatility that followed (realised vol rises at
every step). But the high handles were, on median, the *best* times to own the S&P over the next month, because the
VIX mean-reverts. The price of that is the tail: the worst 5% of months at 35+ lost 15%. Windows overlap, so a
3-week panic is ~15 rows, not 15 independent samples.

**VVIX (2007–2026), next 21 sessions:**

| VVIX | Days | Avg VIX | Realised vol after | VIX change after | S&P down |
|---|---|---|---|---|---|
| <90 | 2,321 | 17.6 | 14.7 | +1.0 | 37% |
| 90–110 | 1,901 | 19.3 | 16.0 | +0.2 | 33% |
| 110–130 | 621 | 25.4 | 21.0 | −1.6 | 33% |
| 130–150 | 98 | 32.6 | 23.9 | −7.4 | 20% |
| >150 | 35 | 48.4 | 35.5 | −19.7 | 6% |

Verdict on the "VVIX Emotional Cheat Sheet": its ">150: panic, often preceding sharp sell-offs" is **not** what
happened next. VVIX above 150 marked the climax: the VIX fell ~20 points over the following month and the S&P rose
94% of the time (few episodes, overlapping). Its tip "VVIX rising while VIX steady = hidden stress" also failed: in the
88 cases (VVIX +10% in 5 days, VIX within ±5%), the VIX rose **0.7%** over the next month against **3.9%** for all
days.

**Term structure (VIX/VIX3M, 2006–2026):** backwardation on **10.8%** of days. Next 21 sessions: realised vol 30.9
in backwardation vs 14.3 in contango; S&P mean return +1.6% vs +0.8%. Backwardation says "volatile now",
not "sell".

**IDX link (IHSG, 2000–2026):** after a US session where the VIX rose 15%+ (212 cases), the IHSG's *same* session
closed down **70.3%** of the time (base 45.7%), mean −0.83%: contagion that happens at the Jakarta open. The session
*after* that rose 59.0% (base 54.2%), mean +0.04% (base +0.03%): no rebound edge. In the Brief's 5-year cache the
rebound row reads 71% up on 45 cases: a small-sample result, do not trade it. IHSG next-session size grows with the
VIX handle: average |move| 0.61% at <12 → 1.94% at 35+.

## Objective detection rule
- Handle = floor(VIX) bucketed as above; regime label = handle + term structure sign + VVIX bucket.
- Expected move = spot × IV × √(N/252).
- All look-ups use the VIX close known at decision time: a US close is known in Jakarta from about 04:15 WIB next day
  (the Brief's 16:30 decision time sees the previous US close).

## Parameters
Horizon (21 sessions), handle edges (12/16/20/26/35), spike threshold (15%), VVIX buckets (90/110/130/150).

## Variants and where schools disagree
- "Fear gauge" vs "price of variance": the decomposition ([[VIX Decomposition]]) shows the VIX can rise on a *rally*
  when traders bid upside calls (Liberation Day 2025).
- Contrarian ("buy when VIX > 30") vs trend ("high VIX = stay out"): the table supports a contrarian *median* with a
  much fatter left tail; sizing must shrink as the handle rises (vol targeting).
- VXN for the Nasdaq, VIX for the S&P; there is no IDX volatility index.

## Pitfalls
- VIX is not tradable; VIX ETPs roll futures and decay in contango.
- Daily closes only here; intraday VIX can print far higher (Aug 5, 2024: 65 pre-open, ~38 close).
- Cheat-sheet thresholds are folklore until measured; two of the four tips checked here failed.

## Data required
Yahoo `^VIX ^VIX9D ^VIX1D ^VIX3M ^VVIX ^VXN ^SKEW ^GSPC ^NDX ^JKSE` (free, daily).

## Used by
- Quant → Volatility tab (regime, handle table, variance premium, term structure); IDX Brief → "US volatility (VIX)".
- [[Gamma Exposure (GEX)]], [[Itô's Lemma]], [[VIX Decomposition]].

## Sources
Cboe VIX product pages and specifications (read 2026-11-25); Cboe VIX methodology white paper; Cboe "The VIX Index
Decomposition" (2025-08-01); SqueezeMetrics "Gamma Exposure" (2017). Investopedia's VIX page refused automated
reading, so nothing here is taken from it.

## Connections (2026-11-27)
- **Clustering:** the 34-session half-life is volatility clustering in the index. See [[Autocorrelation and Ljung-Box]]. In [[2026-11-27 Time-series tests on IDX]] the same effect shows on IDX stocks and IHSG (squared-return Ljung-Box rejects).
- **Tails:** 82% of days inside VIX/sqrt(252) against 68% for a normal curve is a fat-tail fact. See [[Fat Tails and Jarque-Bera]].
- **Handles are regimes:** the handle table is a hand-made regime map. [[Regime Switching Models]] would estimate it. The note says size must shrink as the handle rises: [[Volatility Targeting and Managed Portfolios]].
- **Mean reversion:** AR(1) on log VIX is the OU fit. The formal unit-root check ([[Stationarity and Unit Roots]]) was not run in this note.
- **Use:** US index context and sizing (measured: VIX above later realised vol on 85% of days). For IDX the link is contagion at the Jakarta open (IHSG same-session down 70.3% after a VIX rise of 15%+); the following session shows no rebound edge. Do not port the handles to IDX stocks or crypto.
