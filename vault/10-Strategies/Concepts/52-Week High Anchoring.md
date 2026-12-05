---
type: concept
status: draft
family: Quant
aliases: ['52-week high momentum', 'Nearness to the 52-week high', 'Anchoring on the 52-week high', 'George-Hwang', 'high-52w']
detector: concept id `high-52w` (config/concepts.yaml); DSL `close > prev(highest(close,250),1)`; nearness `close / highest(close,250)`
tags: [concept, quant, anomaly, behavioural, momentum, idx]
source: claude
updated: 2026-11-27
---
# 52-Week High Anchoring

## Definition
Stocks trading **near** their 52-week high tend to keep outperforming stocks far from it. George and Hwang (2004) rank stocks by
nearness to the high:

$$\text{nearness}_{i,t} = \frac{P_{i,t-1}}{\text{High}_{i,t-1}^{52w}}$$

Buy the highest group (close to 1), sell the lowest. The signal is a **level** ratio, not a past return. It differs from
[[Cross-Sectional Momentum]], which ranks on 12-1 returns.

## Why it should work
- **Anchoring (behavioural).** Traders treat the 52-week high as a reference point. Near it, they judge good news as already
  "worth" a price near the old high and are slow to pay more. The authors' argument is that stocks near the high have
  recently had good news, when this bias is strongest, so prices under-react and then drift up. When the stock breaks the high,
  the anchor releases and buyers follow.
- **Not a risk story.** The authors report the forecasts do not reverse in the long run, which a risk premium would not need.
- **A tax angle** is cited for why nearness to the 52-week **low** does not predict in the same way (second-hand).

## Evidence in the literature
- George and Hwang (2004), *Journal of Finance* 59(5), 2145-2176. US stocks, 1963-2001 (per a search summary of the paper).
  Nearness to the 52-week high explains a large part of momentum profits and dominates past returns for individual and
  industry stocks. Profit size per month: I could not verify the figure in this session; read the paper's tables before quoting.
- Du (2008), per a search summary: across 18 stock indexes, 52-week-high momentum profits **reverse** in the long run. This
  conflicts with the "no long-run reversal" claim. Another summary says profits appeared in 18 of 20 major markets.
- Huddart, Lang and Yetman (2009) obtain conflicting results for stocks crossing the high or low (second-hand).
- A later study finds both price momentum and 52-week-high momentum pay only when the 52-week high is near the stock's
  **all-time** high (second-hand, search result).
- **Decay.** McLean and Pontiff (2016, *Journal of Finance* 71(1), 5-32): about 32% lower bound across 97 predictors (excerpt only).
- Sentiment: momentum strategies, including 52-week-high ones, are strongly affected by investor sentiment (second-hand).

## Emerging markets / Indonesia evidence
- Kurniawan (2019, ICBMR 2018 proceedings, Bali): "Performance Evaluation of Momentum Strategy using 52-week high data in
  Indonesia Stock Exchange period 2012-2016", measured with Sharpe, Treynor and Jensen. I could not retrieve the result text,
  so I cannot say whether the effect held. Result: not read.
- A Taiwan study reports the strategy is notably profitable there (second-hand).
- Edgewise's own measurement (below) is the only IDX evidence in hand.

## How it backs a confluence in Edgewise
This is the idea behind the IDX 52-Week High Hold family. Hypothesis in the strategy note
([[IDX 52-Week High Hold]]): a close above the 250-session closing high still has room to run because traders anchor on the old
high. The DSL form:
- Break: `close > prev(highest(close,250),1)`.
- Fresh break after a base (v4): `prev(highest(close,250),1) <= prev(highest(close,250),21)`.
- Nearness (hypothesis, not in a strategy): `close / highest(close,250) > 0.95`.

**What the evidence says about "why they work".** The honest answer is: they do not yet prove the anchoring story.
- v1 LQ45, out-of-sample 80 trades: +0.254R, PF 1.40, but the median stock lost (-0.305R) and 17 of 38 were positive. The
  note's own verdict: "not an edge yet".
- v4, All IDX out-of-sample 423 trades: +0.41R, PF 1.65, drawdown 27.9%; v6 (adds `atr_pct <= 6`): 354 trades, +0.49R, PF 1.78,
  drawdown 22.6%, 6 of 6 gates, a forward-test candidate. 2026 entries were -0.21R (120 trades) and the median stock was -0.55R.
- v4's strategy file is marked `status: rejected`; v6 is the candidate. A candidate after three out-of-sample looks is not a
  result ([[IDX 52-Week High Hold]], v6 section).
Anchoring predicts a gain after the break on average; the measured gain is carried by a few large winners and by the 2025 rally,
and it depends on the market ([[Market Breadth]]: 52-week-type entries lost in low-breadth regimes). So this fits "momentum with a
trend filter" at least as well as "anchoring".

## In Edgewise
- Function: concept `high-52w`; strategies `strategies/idx-52w-high-hold-v4.yaml` and later versions.
- Who reads it: research technicals (distance to the 52-week high), strategy-lab designer and edge-critic (the story vs the
  measured result), backtest validator, screener (new-high lists), trade-planner.
- Measured on IDX: see [[2026-11-27 Quant anomalies on IDX]]

## Sources
- George and Hwang 2004 (abstract summaries): https://academicnewsletter.sufe.edu.cn/info/361244 ; https://alphaarchitect.com/the-secret-to-momentum-is-the-52-week-high/ (checked 2026-11-27; full paper not read)
- Related evidence: https://experts.nau.edu/en/publications/the-52-week-high-and-momentum-investing-in-international-stock-in/ ; https://acfr.aut.ac.nz/__data/assets/pdf_file/0011/56468/657406-H-Yu-Nearness-to-the-52-week-high-and-low-prices,-past-returns,-and-average-stock-returns.pdf ; https://ijbesar.ihu.gr/docs/volume16_issue1/16_01_07.pdf (checked 2026-11-27)
- Kurniawan 2019: https://atlantis-press.com/proceedings/icbmr-18/55914322 (checked 2026-11-27)
- McLean and Pontiff 2016: https://econpapers.repec.org/RePEc:bla:jfinan:v:71:y:2016:i:1:p:5-32 (checked 2026-11-27)
- Vault: [[IDX 52-Week High Hold]], strategies/idx-52w-high-hold-v4.yaml (read 2026-11-27)


## 2026-12-05 evidence review: the first days after a new high
- George and Hwang (2004), *Journal of Finance* 59(5), 2145-2176: abstract wording confirmed again (nearness to the 52-week high explains a large part
  of momentum profits, beats past returns for individual and industry stocks, no long-run reversal). The monthly profit figure is still not read: the
  author's PDF could not be parsed here. The paper ranks stocks by nearness; it does not test entry timing after the break.
- Huddart, Lang and Yetman (2009), *Management Science* 55(1), 16-31: volume spikes in the week price crosses a 52-week high or low, stays high for several
  weeks, then fades. A CXO summary (2008-09-15) gives about 0.6% four-factor abnormal return in the next week after a high for the smallest-cap quartile
  (2,000 stocks, 1982 to 2006). Unverified against the paper.
- No study found of what happens in the first sessions after a new high on IDX.
- Entry-timing evidence (buy the break, wait for a pullback, wait for follow-through), failed-breakout counts and limit-order adverse selection are in
  [[Breakout Entry Timing and Failed Breakouts]].
- Sources: https://econpapers.repec.org/RePEc:inm:ormnsc:v:55:y:2009:i:1:p:16-31 ; https://www.cxoadvisory.com/technical-trading/trading-after-52-week-highs-and-lows/ (read 2026-12-05)
