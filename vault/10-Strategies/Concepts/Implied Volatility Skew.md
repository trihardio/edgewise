---
type: concept
status: draft
family: Quant
aliases: ['Volatility skew', 'Volatility smirk', 'Risk reversal', '25-delta risk reversal', 'Cboe SKEW index', 'SKEW', 'Butterfly']
detector: edgewise.quant.optionsflow:skew_state, edgewise.quant.optionsflow:rr25
tags: [concept, quant, options, volatility, crypto, us]
source: claude
updated: 2026-11-25
---
# Implied Volatility Skew

## Definition
Implied volatility differs by strike. For equity indexes, out-of-the-money puts carry higher implied vol than calls at the
same distance: the **skew** (or smirk). Two ways to read it:
- **Risk reversal (RR25)**: `IV(25-delta call) - IV(25-delta put)`, in vol points. Negative = puts richer = downside
  protection in demand. Crypto desks quote this daily. **Butterfly (fly25)** = average of the two wings minus ATM
  vol: how fat the tails are priced.
- **Cboe SKEW index**: a number built from S&P 500 out-of-the-money option prices that is 100 for a normal distribution
  and rises as the left tail is priced fatter `(100 = normal distribution: from memory, unverified)`. Cboe describes it as the price of tail-risk protection, not a forecast.
  Reading on 2026-11-24: 139.16.
The skew is a **price**: it moves when someone pays up for protection. Why they pay (hedge, fear, a dealer short of
gamma) is not in the number. See [[Options Flow]] on net buying pressure.

## Objective detection rule
- SKEW index state: `skew_state(SKEW, 252)`: +1 if the trailing 252-day mid-rank is at least 0.9, -1 if at most 0.1,
  else 0. Causal; decision at the close, entry next open.
- RR25 from a chain (`rr25`): for one expiry, take out-of-the-money options only (puts below the forward, calls at or
  above it), compute each option's absolute delta with Black on the forward (r = 0) and its quoted implied vol, then
  interpolate vol at 0.25 delta on each side. Returns None if the strikes do not reach 25 delta on both sides.
  Deribit: the expiry with at least 7 days left and closest to 30 days (`book_summary`).

## Parameters
| Name | Default | Notes |
|---|---|---|
| rank window | 252 | trading days |
| tails | 0.9 / 0.1 | deciles |
| delta | 0.25 | RR and butterfly point |
| expiry | closest to 30 days, at least 7 | crypto book only |

## Variants and where schools disagree
- **Skew predicts stock returns (cross-section)** versus **skew is a price of crash insurance, not a forecast (index)**.
  The stock-level studies below rank thousands of stocks; the SKEW index is one series with few independent episodes.
- 25-delta RR versus 10-delta (deeper tail) versus the Cboe tail-weighted index.
- Sticky-strike versus sticky-delta conventions change how the skew is quoted over time, not what it predicts.

## Pitfalls
- High SKEW is **not** a crash warning by itself (see Measured). The level of SKEW and of VIX are only weakly linked
  (Spearman -0.19 over 1990-2026), so the VIX level does not explain it.
- Daily Yahoo and Cboe closes of the SKEW index are close-to-close; 16 SPY trading days are missing from the Cboe SKEW
  file (1998 to 2024), 61 from VVIX (59 in 2006).
- RR25 from a single expiry mixes a term-structure effect with a skew effect; compare at fixed maturity.
- Deribit snapshot is a single point in time; there is no free history of the book.

## Data required
Free: `cdn.cboe.com/api/global/us_indices/daily_prices/SKEW_History.csv` (1990-01-02 to date, 9,277 rows). Deribit public
`get_book_summary_by_currency` (mark IV per strike). Paid: OptionMetrics volatility surface for per-stock skew.

## Evidence
| Source | Finding | Weight |
|---|---|---|
| Xing, Zhang and Zhao, *JFQA* 45(3), 2010, 641-662 | Stocks with the steepest individual-option smirks underperform the flattest by about 10.9% a year; informed traders buy OTM puts on bad news (figure from a secondary summary of the abstract) | Peer-reviewed `(figure unverified)` |
| Cremers and Weinbaum, *JFQA* 45(2), 2010 | Puts relatively expensive versus calls predicts lower returns, about 50 bp a week between extremes; fading over the sample | Peer-reviewed; abstract checked |
| Bollen and Whaley, *JF* 59(2), 2004 | Net buying pressure of public order flow shapes implied-vol functions; index puts dominate for indexes | Peer-reviewed; catalogue records |
| LSE working paper "The SKEW index: extracting what has been left" | The downside component of SKEW keeps predictive power for returns after tail-risk controls and out of sample | Authors and venue not retrieved `(unverified)` |
| R-bloggers, "SKEWed perceptions" (2019) | No clear pattern; average monthly returns fall when SKEW is in the top two quintiles | Practitioner blog |
| Alexander et al., *J. Financial Markets* 63, 2023 | Deribit BTC option prices respond to net buying pressure | Peer-reviewed; preprint abstract |
Sources checked 2026-11-25. The strong results are **cross-sectional stock** results; there is no peer-reviewed support
found here that the index SKEW timing S&P returns works.

## Measured on Edgewise data (2026-11-25)
Script `scripts/learn_optionsflow.py`. SKEW 1990-01-02 to 2026-11-24; SPY from 1993, QQQ from 1999; first ranked day
1990-12-28. Top decile = 1,268 days in 402 runs, 272 independent 10-day signals. IS/OOS 70/30, entry next open,
non-overlapping, intervals 95% bootstrap.
**H3: does SKEW top decile precede weaker returns or deeper drawdowns?**
| Cell | IS vs all days | OOS vs all days | Verdict |
|---|---|---|---|
| SPY 10-day return | +0.27% vs +0.40% (n=179) | +0.64% vs +0.60% (n=85) | no edge |
| QQQ 10-day return | +0.48% vs +0.42% (n=146) | +0.84% vs +0.75% (n=66) | no edge |
| SPY 10-day worst drawdown | -2.29% vs -2.45% | -1.58% vs -2.18% | no edge (OOS shallower, opposite of H3) |
| QQQ 10-day worst drawdown | -2.98% vs -3.60% | -2.32% vs -3.08% | "supports" but **opposite sign**: drawdowns were *shallower* |
Same pattern at 5 days (QQQ -2.09% vs -2.56% IS, -1.70% vs -2.16% OOS). So the only significant H3 cells say a high SKEW
precedes **milder** drawdowns, not larger ones. I checked the obvious explanation
and it fails: the VIX averaged 19.1 on top-decile SKEW days against 19.3 on all days (median 16.4 vs 17.4), so these are
not just calm markets. The cause is unknown. Returns after high SKEW are indistinguishable
from the baseline at 5, 10 and 20 days for SPY and QQQ.
Verdict: **no evidence that the SKEW index top decile warns of weaker returns or deeper drawdowns.** The "supports" label
in the JSON for the two QQQ drawdown cells means a significant effect in the wrong direction for the hypothesis; with 12
H3 cells tried, one family of significant results is not strong either way.
Crypto: Deribit BTC book on 2026-11-25: RR25 -10.9 vol points (puts richer), 25-delta put IV 59.6%, call 48.6%, ATM
52.6%, fly +1.5. One snapshot; cannot be tested.

## Used by
- [[Options Flow]], [[Put-Call Ratio]], [[VIX Term Structure]], [[VIX]], [[VIX Decomposition]], [[Gamma Exposure (GEX)]]

## Connections (2026-11-27)
- **The tail is priced here:** skew and the butterfly are the market's price for the tails that [[Fat Tails and Jarque-Bera]] measures in realised returns. Compare the two before calling tails cheap or rich (hypothesis).
- **Lottery demand:** steep single-stock smirks and the [[MAX Effect (Lottery Stocks)]] both concern investors' taste for tail payoffs. Any link is a hypothesis, not measured in Edgewise.
- **Trials:** 12 H3 cells and no support. See [[Deflated Sharpe Ratio and Backtest Overfitting]].
- **Source check (2026-11-27):** the "100 = normal" statement marked unverified above is only partly confirmed. Wikipedia's [SKEW](https://en.wikipedia.org/wiki/SKEW) page says 100 means low perceived risk of outlier returns and higher values mean more tail risk. Cboe's own white paper was not retrieved, so the exact formula is still unchecked.
- **Use:** context only for US index and BTC options (RR25 on Deribit). Measured here: SKEW top decile gave no edge on SPY or QQQ, and the significant drawdown cells ran the wrong way. It cannot veto or back a trade. No IDX use.
