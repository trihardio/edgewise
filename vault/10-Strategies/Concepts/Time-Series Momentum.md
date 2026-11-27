---
type: concept
status: draft
family: Quant
aliases: ['TSMOM', 'Time series momentum', 'Trend following (academic)', 'Absolute momentum', 'Managed futures trend']
detector: not built as a named function (DSL expression only: roc(close,250) > 0, sma/ema trend filters)
tags: [concept, quant, momentum, trend, idx, crypto]
source: claude
updated: 2026-11-27
---
# Time-Series Momentum

## Definition
An asset's **own** past return predicts its **own** future return. Past 12 months up: go long. Past 12 months down: go short (or
stand aside). No ranking against other assets. Moskowitz, Ooi and Pedersen (2012) scale each position to a common volatility:

$$r^{TSMOM}_{t+1} = \operatorname{sign}\!\big(r_{t-12m,\,t}\big)\cdot \frac{\sigma_{\text{target}}}{\sigma_{t}}\cdot r_{t+1}$$

Compare [[Cross-Sectional Momentum]]: it ranks stocks against each other and is long the top, short the bottom, so it is market-neutral.
TSMOM can be **all long** in a bull market and all short in a bear. It is a trend rule on each asset.

## Why it should work
- **Behavioural.** Initial under-reaction followed by delayed over-reaction (sentiment theories). The paper's pattern of persistence over 1 to 12 months then
  partial reversal at longer horizons fits that.
- **Risk / flow.** Hedgers in futures trade against trends and pay speculators who follow them (a risk-transfer story, named in the
  literature, not tested here).
- **Volatility scaling** makes the return stream stable, which is half the reason the strategy looks good (see
  [[Volatility Targeting and Managed Portfolios]]).

## Evidence in the literature
- Moskowitz, Ooi and Pedersen (2012), *Journal of Financial Economics* 104(2), 228-250. Significant time series momentum in equity index,
  currency, commodity and bond futures, for each of 58 liquid instruments. Returns persist over 1 to 12 months, then
  partly reverse. The standard version: 12-month lookback, 1-month hold. AQR's data cover 1985 to 2009 (original) and are updated monthly.
- Does it beat cross-sectional momentum? The paper says the two are related but TSMOM is its own source; I did not verify
  the decomposition numbers. Do not quote a Sharpe ratio from here.
- **Decay.** McLean and Pontiff (2016, *Journal of Finance* 71(1), 5-32): about 32% lower bound across 97 equity predictors
  (excerpt only). Futures trend following is outside that sample. Trend profits have been weaker in the 2010s in many
  accounts, but I have no verified source in this session.
- Clare et al. (named in a search summary): on international equity markets, adding relative momentum to trend following
  gave a small return gain and little risk-adjusted gain.

## Emerging markets / Indonesia evidence
- Georgopoulou and Wang (University of York discussion paper 1506, 2015, "The Trend is Your Friend"): emerging markets show much **higher** TSMOM returns than developed
  ones, but the effect lasts a shorter time and fades faster; the gap disappears once the currency component is controlled for
  (search summary; paper not read).
- Sulistiawan et al. (2020, *Int. J. of Trade and Global Markets* 13(1), 52-60): trend-following indicators on the Indonesian stock market.
  Performance figures not seen.
- A 2026 study by Nanda et al. on **overnight** momentum in Indonesia finds cross-sectional and time-series strategies fairly
  persistent. That is overnight returns, not close-to-close trend.
- No Indonesian-index TSMOM study with figures was verified.

## How it backs a confluence in Edgewise
Hypothesis. A stock-level trend gate on daily bars:
- Long only when `roc(close,250) > 0` (own 12-month return positive), or the 52-Week family's `ma50 > ma200`.
- On crypto, a shorter look-back is more likely (the existing momentum note says crypto momentum is weekly and concentrated in
  larger coins), for example `roc(close,30) > 0`.
This is not new to Edgewise: the daily trend strategies already hold `ma50 > ma200`. What TSMOM adds is the **volatility scaling**
(size down when volatility is high), and the **time-series** reading of the market itself: IHSG's own trend. The vault
tested IHSG trend as a filter and found mixed evidence, so no DSL function was added for it (Decision Log, entry that says "No DSL function was added for IHSG's own trend (`ix_*`)").
Short side: not available on IDX for retail (`short_selling: false`), so Edgewise can only take the "stand aside" half.

## In Edgewise
- Function: not built as a named signal. DSL `roc`, `sma`, `ema`, `supertrend_dir`, `adx`.
- Who reads it: research technicals (trend state), strategy-lab designer and edge-critic (is a new "trend" rule different from
  `ma50 > ma200`?), backtest validator, screener.
- Measured on IDX: see [[2026-11-27 Quant anomalies on IDX]]

## Sources
- Moskowitz, Ooi, Pedersen 2012: https://econpapers.repec.org/RePEc:eee:jfinec:v:104:y:2012:i:2:p:228-250 ; https://papers.ssrn.com/abstract=2089463 ; AQR data https://www.aqr.com/library/data-sets/time-series-momentum-original-paper-data (checked 2026-11-27)
- Georgopoulou and Wang (author attribution from a search summary; the two URLs were returned together, title match confirmed only for the first): https://pure.manchester.ac.uk/ws/portalfiles/portal/39718724/The_Trend_is_Your_Friend_Time_Series_Momentum_Strategies_Across_Equity_and_Commodity_Markets.pdf ; https://www.york.ac.uk/media/economics/documents/discussionpapers/2015/1506.pdf (checked 2026-11-27)
- Sulistiawan et al. 2020: https://ideas.repec.org/a/ids/ijtrgm/v13y2020i1p52-60.html (checked 2026-11-27)
- Nanda et al. 2026: https://businessperspectives.org/images/pdf/applications/publishing/templates/article/assets/25049/IMFI_2026_04_Nanda.pdf (checked 2026-11-27)
- McLean and Pontiff 2016: https://econpapers.repec.org/RePEc:bla:jfinan:v:71:y:2016:i:1:p:5-32 (checked 2026-11-27)
