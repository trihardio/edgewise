---
type: concept
status: draft
family: Quant
aliases: ['MAX effect', 'Lottery stocks', 'Lottery demand', 'Maximum daily return', 'MAX']
detector: not built (DSL expression only: highest(roc(close,1),20))
tags: [concept, quant, anomaly, behavioural, idx]
source: claude
updated: 2026-11-27
---
# MAX Effect (Lottery Stocks)

## Definition
MAX is the largest single-day return a stock had in the past month (about 21 trading days). Stocks with a high MAX earn **lower**
returns next month than stocks with a low MAX. The stock looks like a lottery ticket: a small chance of a huge day.

$$\text{MAX}_{i,t} = \max_{d \in \text{last 21 days}} r_{i,d}$$

Sort stocks into deciles on MAX. The "MAX effect" is the spread: decile 10 (highest MAX) minus decile 1 is negative.

## Why it should work
- **Behavioural.** Some investors overpay for skewed, lottery-like payoffs (a preference for positive skew). Demand bids the
  price up, so the future return is low. This is the same demand story as in the [[Low-Beta Anomaly]].
- **Not a risk story.** A higher price for a lottery stock means a lower expected return, the reverse of what risk pricing
  would say.
- **Limit to arbitrage.** The fix is to short the lottery stocks. Shorting is costly or impossible for many small stocks,
  so the mispricing stays. IDX is effectively long-only for retail (`config/markets.yaml`, `short_selling: false`), so the
  usable part is **avoiding** high-MAX stocks, not shorting them.

## Evidence in the literature
- Bali, Cakici and Whitelaw (2011), *Journal of Financial Economics* 99(2), 427-446. Portfolio and firm-level tests find a
  negative, significant link between MAX and next-month return. Lowest-MAX decile beats highest-MAX decile by over 1% per
  month, raw and risk-adjusted. Robust to size, book-to-market, momentum, short-term reversal, liquidity and skewness.
  Adding MAX reverses the "idiosyncratic volatility" result of Ang et al. ([[Idiosyncratic Volatility Puzzle]]).
- Other markets named in the Indonesian study below: Australia (Zhong and Gray 2016), Turkey (Alkan and Guner 2018),
  Europe (Walkshausl 2014).
- **Decay.** McLean and Pontiff (2016, *Journal of Finance* 71(1), 5-32): about 32% lower bound on the publication effect over 97
  predictors (one excerpt, not checked against full text). MAX-specific decay not found.

## Emerging markets / Indonesia evidence
Found one direct study. Julianto and Ekaputra (2020), "Max-Effect in the Indonesian Market" (RePEc handle `mfa/journl`, vol 28
issue 2, pp 19-27), data July 2013 to June 2018, ten MAX-sorted portfolios, Fama-French three-factor and Fama-MacBeth
regressions. Long high-MAX, short low-MAX gave a raw and risk-adjusted return of **-1.6% per month**. At stock level, MAX
and market cap were negatively related to next-month return. Last month's MAX also predicted this month's MAX, which the
authors read as a taste for lottery stocks. Five years of data is short, and the portfolio is long-short, which IDX retail
cannot hold.

**IDX auto-rejection caps the daily move.** In `config/markets.yaml` the upper limit (ARA) is 35% for prices up to 200,
25% up to 5,000, 20% above (valid to 2026-12-31). So MAX on IDX cannot exceed those caps, and a stock locked at ARA for
several days shows a MAX equal to the cap. Two effects: (1) MAX is a truncated, lumpy signal, many stocks tie at the cap;
(2) the true "lottery" day is hidden when the stock cannot trade at fair value, so a cap day may under-state demand. This is
my reading of the rule, not a published result.

## How it backs a confluence in Edgewise
Hypothesis. Use it as a **veto**, not an entry:
- Skip a long when `highest(roc(close,1),20) > 15`, or when the stock hit the ARA cap in the last 21 sessions. Pairs with
  the junk filter that already drops illiquid names.
- It overlaps with high ATR percent. The 52-Week v6 rule `atr_pct <= 6` already removes the most volatile names, so test
  whether MAX adds anything beyond it before adding a rule.

## In Edgewise
- Function: not built. `highest(roc(close,1),20)` is the DSL form.
- Who reads it: screener (rank out lottery names), research technicals (flag a recent ARA spike as exhaustion risk), strategy-lab
  edge-critic (ask if a winning backtest is just lottery names), backtest validator.
- Measured on IDX: see [[2026-11-27 Quant anomalies on IDX]]

## Sources
- Bali, Cakici, Whitelaw 2011: https://econpapers.repec.org/RePEc:eee:jfinec:v:99:y:2011:i:2:p:427-446 and https://www.nber.org/papers/w14804.pdf (checked 2026-11-27)
- Julianto and Ekaputra 2020: https://ideas.repec.org/a/mfa/journl/v28y2020i2p19-27.html (checked 2026-11-27)
- McLean and Pontiff 2016: https://econpapers.repec.org/RePEc:bla:jfinan:v:71:y:2016:i:1:p:5-32 (checked 2026-11-27)
- IDX auto-rejection limits: `config/markets.yaml`; press: https://databoks.katadata.co.id/en/finance/statistics/2710e31ce226ba1/this-is-the-latest-2023-stock-auto-rejection-limit (checked 2026-11-27)
