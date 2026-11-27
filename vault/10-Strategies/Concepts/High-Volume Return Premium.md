---
type: concept
status: draft
family: Quant
aliases: ['High-volume premium', 'Volume shock', 'Abnormal volume', 'Visibility hypothesis', 'Attention and volume']
detector: DSL `rvol(n)` (volume / sma(volume, n), edgewise.ta.library.rel_volume)
tags: [concept, quant, anomaly, volume, attention, idx]
source: claude
updated: 2026-11-27
---
# High-Volume Return Premium

## Definition
Stocks with unusually **high** trading volume over a day or a week tend to earn higher returns over the following month. Stocks with unusually low volume
tend to earn lower ones. Gervais, Kaniel and Mingelgrin (2001) call the gap the high-volume return premium. "Unusual" means high against the
stock's own history. The matching Edgewise measure is relative volume:

$$\text{rvol}_t(n) = \frac{V_t}{\frac{1}{n}\sum_{k=0}^{n-1}V_{t-k}}$$

(per `ta/library.py`: today's volume divided by its n-day simple average, which includes today. A spike of 5x normal volume with n = 20 reads about 4.2x, not 5x: (19 x 1 + 5) / 20 = 1.2 in the denominator.)

## Why it should work
- **Visibility / attention (the authors' idea).** A volume shock makes a stock more visible. More investors notice it, the pool of potential
  buyers grows, and demand rises. This is a behavioural, attention-based story. It links to Barber and Odean's attention-driven buying
  of individual investors (named from memory, not checked).
- **Not liquidity or risk, according to the authors.** Return autocorrelations, firm announcements, market risk and liquidity do not appear
  to explain the result.
- **Caveat.** High volume often comes with news. Some of the premium may be post-news drift ([[Earnings Surprise and Drift]]).

## Evidence in the literature
- Gervais, Kaniel and Mingelgrin (2001), *Journal of Finance* 56(3), 877-919: stocks with unusually high (low) trading volume over a day or a week tend to
  appreciate (depreciate) over the next month. I could not retrieve the sample period or the monthly size of the premium in this
  session; read the paper before quoting one.
- A later paper on the "real side" of the premium exists (*Management Science*), found by the search; not read.
- **Decay.** McLean and Pontiff (2016, *Journal of Finance* 71(1), 5-32): about 32% lower bound across 97 predictors (excerpt only). No volume-specific decay figure found.
- Related caution: volume is the cheapest signal to see, so crowded.

## Emerging markets / Indonesia evidence
Thin and mixed. I read abstracts only.
- A Diponegoro University paper on extreme trading volume and expected returns on the IDX, 2008-2012: a pattern in average returns, but
  statistical tests show no significant difference, so the portfolio strategy had no significant effect.
- Several IDX studies find a positive **contemporaneous** link between volume and return (2013-2017; LQ45 2020-2024 thesis). That is not
  forecasting.
- A 2026 working paper (Google-search attention, 2021-2025) finds attention predicts next-week abnormal **volume**, most clearly, not returns.
- No IDX study of the premium as published was verified.
- Vault measurement on IDX: breakouts of 5 to 40 sessions with a volume spike **lost** after IDX costs (reported in the 52-Week note
  [[IDX 52-Week High Hold]]; the underlying brief note was not found at that link when checked on 2026-11-27).
  Edgewise's trend strategies replaced the volume spike with a calm-ATR filter for that reason.

## How it backs a confluence in Edgewise
Hypothesis, to be measured:
- Entry on attention: `rvol(20) > 3 and roc(close,1) > 3` (volume three times normal on a positive day), then hold with a normal ATR stop.
  The paper's premium is about the **next month** after the volume event, not an immediate breakout, so test a delay: enter on
  `prev(rvol(20),3) > 3` and the stock still above the volume-day close.
- A weaker use: as a **conviction** item in the confluence score for a breakout (volume confirms), not as a standalone rule.
- Risk: the IDX cost is about 0.4% to 1.3% per round trip (fees 0.15% buy, 0.25% sell plus slippage and ticks); a premium of a
  fraction of a percent a month is not enough alone. A one-day spike on IDX is often a pump or a corporate action, which the
  junk filter and [[Special Situations (PKPU)]] may or may not remove.
- Down-volume spikes are not symmetrical: the paper says low-volume stocks do worse, but a high-volume **down** day is a different case (distribution), see [[Exhaustion]].

## In Edgewise
- Function: `rvol(n)` in the DSL, also `obv()`, `mfi(n)`, `cmf(n)`.
- Who reads it: research technicals (volume context), strategy-lab designer and edge-critic (test with a delay, with costs, and without pumps),
  backtest validator, screener (volume expansion lists; the crypto screener already looks at volume expansion).
- Measured on IDX: see [[2026-11-27 Quant anomalies on IDX]]

## Sources
- Gervais, Kaniel, Mingelgrin 2001: https://econpapers.repec.org/RePEc:bla:jfinan:v:56:y:2001:i:3:p:877-919 ; https://scholars.duke.edu/publication/773086 ; https://rodneywhitecenter.wharton.upenn.edu/wp-content/uploads/2014/04/9901.pdf (checked 2026-11-27)
- Real-side paper: https://pubsonline.informs.org/doi/suppl/10.1287/mnsc.2020.3886 (named only)
- Indonesia: https://ejournal3.undip.ac.id/index.php/djom/article/download/3221/3155 ; https://journal.ugm.ac.id/jieb/article/download/6261/17870 ; https://zenodo.org/records/18821765 (checked 2026-11-27)
- McLean and Pontiff 2016: https://econpapers.repec.org/RePEc:bla:jfinan:v:71:y:2016:i:1:p:5-32 (checked 2026-11-27)
- `src/edgewise/ta/library.py` (read 2026-11-27)
