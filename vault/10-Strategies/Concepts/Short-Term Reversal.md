---
type: concept
status: draft
family: Quant
aliases: ['Short-term reversal', 'One-month reversal', 'Weekly reversal', 'STR', 'Contrarian short-term', 'Liquidity provision']
detector: not built (DSL expression only: roc(close,n), zscore(close,n), rsi(close,n))
tags: [concept, quant, anomaly, reversal, idx]
source: claude
updated: 2026-11-27
---
# Short-Term Reversal

## Definition
Stocks that fell over the past week or month tend to bounce in the next week or month. Stocks that rose tend to give some back.
It is the opposite of momentum, and the horizon is short. [[Cross-Sectional Momentum]] skips the most recent month for this
reason.

Signal for a stock i at the close of period t (week or month):

$$R_{i,t} = \frac{P_{i,t}}{P_{i,t-1}} - 1 \qquad \text{trade the next period: long the lowest } R_{i,t}\text{, short the highest}$$

In statistical terms it is a negative first-order autocorrelation of returns ([[Autocorrelation and Ljung-Box]]).

## Why it should work
- **Liquidity provision (the main explanation).** A big seller pushes the price below its fair value to find a buyer. The
  buyer who steps in is paid for absorbing the order, then the price comes back. Reversal is the pay of the market maker.
  Lehmann (1990) frames it as inefficiency in the market for liquidity around large price changes.
- **Overreaction (behavioural).** Investors chase a move, then correct.
- **Risk or bid-ask bounce (a caveat, not a cause).** Part of the measured reversal is the price flipping between bid and
  ask. That is not a tradable profit.

## Evidence in the literature
- Jegadeesh (1990), *Journal of Finance* 45(3), 881-898: negative, highly significant first-order serial correlation in
  monthly returns. Extreme-decile abnormal-return difference of 2.49% per month over 1934-87 (as reported in the abstract
  record). Positive serial correlation at longer lags, strongest at 12 months.
- Lehmann (1990), *Quarterly Journal of Economics* 105(1), 1-28: one-week winners and losers reverse the next week, and the
  profit survives bid-ask spreads and plausible costs in his tests.
- **Cost warning.** The effect is strongest in small, illiquid stocks and needs high turnover, so net-of-cost evidence is
  thin. I did not find a verified post-2000 net-of-cost number in this session; treat the 2.49% as a gross, 1934-87 figure.
- **Decay.** McLean and Pontiff (2016, *Journal of Finance* 71(1), 5-32) studied 97 predictors and report a lower bound of
  about 32% on the publication effect (one excerpt; full text not checked). Nothing here says reversal in particular
  decayed by that amount.

## Emerging markets / Indonesia evidence
Mixed, and all small-sample or regional-journal work. I did not open the full papers.
- Short-term reversal and profitable contrarian strategies found on the IDX in a COVID-period study (*Jurnal Manajemen*, 2024).
- A 2021 *JMM UNRAM* paper reports reversal; another 2021 study of the 100 most active firms (2019) found the contrarian
  strategy did not give significant returns.
- A 2011 study of 23 property stocks (2004-2008) found no clear profit after size and risk adjustment.

## How it backs a confluence in Edgewise
Hypothesis, untested here. A long entry needs a recent drop plus a reason to think the sellers are done:
- `roc(close,5) < -5` (down more than 5% in 5 bars) together with a regime filter such as `breadth(50) > 0.4`.
- Or `zscore(close,20) < -2`. Both are close to [[Mean Reversion Extremes]] and [[RSI]] dips.
Known risk on IDX: a drop in a falling market is often the start of a larger drop. The vault measured RSI(2) dips
turning negative when breadth was low ([[Market Breadth]]). So reversal needs the breadth gate or it loses.

## In Edgewise
- Function: not built. Expressible with `roc`, `zscore`, `rsi`. The screener's `relative_strength` is a 20-bar return, in
  reversal territory, not momentum ([[Cross-Sectional Momentum]]).
- Who reads it: research technicals (context for a bounce vs a trend), strategy-lab designer and edge-critic (a one-month
  dip rule must show costs and a breadth gate), backtest validator (check net of the IDX round trip), screener.
- Measured on IDX: see [[2026-11-27 Quant anomalies on IDX]]

## Sources
- Jegadeesh 1990: https://econpapers.repec.org/RePEc:bla:jfinan:v:45:y:1990:i:3:p:881-98 (checked 2026-11-27)
- Lehmann 1990 (NBER w2533): https://www.nber.org/papers/w2533 and https://ideas.repec.org/a/oup/qjecon/v105y1990i1p1-28..html (checked 2026-11-27)
- McLean and Pontiff 2016: https://econpapers.repec.org/RePEc:bla:jfinan:v:71:y:2016:i:1:p:5-32 (checked 2026-11-27)
- IDX reversal, 2024: https://doaj.org/article/4a01911af3a8432c955a3f3eed9834ac ; 2021: https://jmm.unram.ac.id/index.php/jurnal/article/download/657/pdf/1815 and https://jmm.unram.ac.id/index.php/jurnal/article/download/657/pdf ; 2011: https://jos.unsoed.ac.id/index.php/performance/article/download/808/607 (checked 2026-11-27)
