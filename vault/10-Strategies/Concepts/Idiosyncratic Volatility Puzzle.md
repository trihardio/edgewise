---
type: concept
status: draft
family: Quant
aliases: ['IVOL puzzle', 'Idiosyncratic risk puzzle', 'Residual volatility', 'Ang-Hodrick-Xing-Zhang']
detector: edgewise.quant.capm.rolling_capm (column resid_vol); no DSL function
tags: [concept, quant, anomaly, volatility, idx]
source: claude
updated: 2026-11-27
---
# Idiosyncratic Volatility Puzzle

## Definition
Idiosyncratic volatility (IVOL) is the part of a stock's volatility that a factor model cannot explain. Take daily returns,
regress them on the Fama-French factors, and measure the standard deviation of the residual:

$$r_{i,d} - r_f = a_i + \beta_i\,\text{MKT}_d + s_i\,\text{SMB}_d + h_i\,\text{HML}_d + \varepsilon_{i,d} \qquad \text{IVOL}_i = \operatorname{std}(\varepsilon_{i,d})$$

Theory says investors who cannot diversify should be paid for holding more of it, so high IVOL should earn **more**. The
puzzle is that high-IVOL stocks earned **less**. See [[CAPM and Beta]] for the residual, and [[Factor Models]] for the factors.

## Why it should work
No agreed cause. Candidates:
- **Lottery demand.** Investors overpay for stocks that can jump ([[MAX Effect (Lottery Stocks)]]). Bali et al. find that adding
  MAX removes the IVOL result, which points to this.
- **Short-term reversal.** Some high-IVOL stocks are last month's big movers ([[Short-Term Reversal]]).
- **Limits to arbitrage.** Shorting volatile small stocks is expensive.
- **Estimation noise.** The residual depends on the model used. A different model gives a different IVOL.
This is the same family as the [[Low-Beta Anomaly]] (the existing note lists the IVOL puzzle among its aliases).

## Evidence in the literature
- Ang, Hodrick, Xing and Zhang (2006), *Journal of Finance* 61(1), 259-299. Stocks with high IVOL against the Fama-French (1993) model
  have "abysmally low average returns". Aggregate-volatility exposure does not explain it. Size, book-to-market, momentum
  and liquidity do not explain it. Effect size: a search summary of the published paper gives a raw spread of **-1.06% per month**
  (top quintile minus bottom); the 2003 draft gave -1.04% raw and -0.83% after Fama-French factors. I did not read the
  tables, so treat -1.06% as second-hand.
- Ang et al. (2009, *Journal of Financial Economics*) follow-up on international markets: a spread of -1.31% per month
  (also second-hand, from the same search).
- Replication: Detzel and Novy report the spread within a few basis points of Ang et al., and still significant for 2001-2016.
- Challenge: Bali, Cakici and Whitelaw (2011) say the effect goes away with MAX in the model.
- **Decay.** McLean and Pontiff (2016, *Journal of Finance* 71(1), 5-32): about 32% lower bound across 97 predictors (excerpt only).

## Emerging markets / Indonesia evidence
Mixed. All small studies; I read abstracts only.
- Nartea et al. (2011), cited in later work: IVOL had a **positive** effect on returns in Malaysia, Singapore, Thailand and
  Indonesia. Pudjianto and Wibowo (2019) found the same for Indonesia.
- A 2006-2018 study of 662 IDX firms finds the Ang et al. puzzle appears when idiosyncratic **tail** risk is used instead.
- A UGM thesis (2009-2019) says the effect is weaker after adjusting for time effects.
So on IDX the sign depends on the estimator and the period. Do not assume the US result.

## How it backs a confluence in Edgewise
Hypothesis, and a weak one: it is a veto, not an entry.
- Skip or down-rank names with a high residual volatility: for example `pct_rank(atr(14)/close*100, 250) > 80`, a proxy for
  total volatility, since the DSL has no beta-stripped version.
- Edgewise already does this in effect: 52-Week v4/v6 use `pct_rank(atr_pct,250) < 67` and `atr_pct <= 6`
  (strategies/idx-52w-high-hold-v4.yaml, [[IDX 52-Week High Hold]]). They were chosen to cut stop distance and tail losses,
  not for the IVOL anomaly, so any benefit here is not evidence for the anomaly.

## In Edgewise
- Function: `edgewise.quant.capm.rolling_capm` returns `beta` and `resid_vol` (per [[Low-Beta Anomaly]]); sorts live in
  scripts/learn_capm.py. Not in the DSL.
- Who reads it: screener (volatility rank), strategy-lab edge-critic (is the winner just high-vol names), backtest
  validator, research technicals as context.
- Measured on IDX: see [[2026-11-27 Quant anomalies on IDX]]

## Sources
- Ang et al. 2006: https://www.nber.org/papers/w10852 and https://econpapers.repec.org/RePEc:bla:jfinan:v:61:y:2006:i:1:p:259-299 (checked 2026-11-27)
- Ang et al. 2009 and replication context: https://www.nber.org/papers/w13739 ; Detzel and Novy: https://cfr.ivo-welch.info/published/papers/detzel2019cross.pdf (checked 2026-11-27)
- Bali, Cakici, Whitelaw 2011: https://econpapers.repec.org/RePEc:eee:jfinec:v:99:y:2011:i:2:p:427-446 (checked 2026-11-27)
- Indonesia: https://jurnal.unmer.ac.id/index.php/jkdp/article/view/4083/6342 ; https://etd.repository.ugm.ac.id/home/detail_pencarian_downloadfiles/584726 ; https://www.mdpi.com/1911-8074/15/10/479 (checked 2026-11-27)
- McLean and Pontiff 2016: https://econpapers.repec.org/RePEc:bla:jfinan:v:71:y:2016:i:1:p:5-32 (checked 2026-11-27)
