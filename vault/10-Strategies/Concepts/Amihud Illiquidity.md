---
type: concept
status: draft
family: Quant
aliases: ['Amihud ratio', 'ILLIQ', 'Illiquidity premium', 'Price impact measure']
detector: not built (DSL expression only: sma(abs(roc(close,1)) / (close*volume), n))
tags: [concept, quant, liquidity, anomaly, idx]
source: claude
updated: 2026-11-27
---
# Amihud Illiquidity

## Definition
How much does the price move per unit of money traded? Amihud (2002) measures it as the average, over D days, of the
absolute daily return divided by that day's traded value:

$$\text{ILLIQ}_{i} = \frac{1}{D}\sum_{d=1}^{D}\frac{|R_{i,d}|}{\text{DVOL}_{i,d}}$$

where DVOL is price times volume. A high number means a small trade moves the price a lot. It needs only daily returns and
volume, so it works where no order-book data exist, which is why it is common for IDX and other emerging markets.

## Why it should work
- **Risk/compensation (the standard view).** Investors want a higher expected return for holding stocks that are costly to sell.
  Amihud and Mendelson (1986) is the theory base. Amihud (2002) also finds that expected **market-wide** illiquidity
  raises expected stock excess returns over time.
- **Behavioural?** Little. It is mostly a cost story, not a mistake story.
- **For a small account the premium is the wrong way round.** The premium is paid for **bearing** illiquidity. Rassam's
  account is small, so it can trade many illiquid names, but each fill costs a wide spread and slippage that the premium may
  not cover. A published premium is gross of the cost you pay to get in and out. The tradable question is the other one:
  can I get my size out at the stop? A high ILLIQ is a warning on **tradability**, whatever it says about **returns**.

## Evidence in the literature
- Amihud (2002), *Journal of Financial Markets* 5(1), 31-56. NYSE stocks, 1964-1997. ILLIQ has a positive, highly significant
  effect on expected return. The effect is larger for small firms, so part of the "size effect" is a liquidity effect.
- Harris and Amato (2019, *Critical Finance Review*) reproduce Amihud's results with current CRSP data and find the measure is no
  better than simpler measures (as summarised by the search result; paper not opened).
- **Decay.** McLean and Pontiff (2016, *Journal of Finance* 71(1), 5-32): about 32% lower bound across 97 predictors (excerpt only).
  Liquidity-related returns tend to be harder to arbitrage, so decay may be smaller; I found no source that tests this.
- No verified size of the premium (percent per month) was found in this session. I do not quote one.

## Emerging markets / Indonesia evidence
Small studies only, all read at abstract level.
- Kurniawan and Husodo (PICEEBA-5, 2020): IDX, 2010-2018 weekly data, Fama-French three-factor plus an Amihud-based
  illiquidity factor split by foreign and domestic buy and sell. Market beta, size, value and the illiquidity factors all matter,
  and foreign investors appear to demand more premium for illiquid stocks.
- A 2015-2022 study of Indonesian firms links a higher Amihud value to a higher cost of equity.
- A 2015-2019 panel of 113 manufacturing firms finds a premium for less-liquid stocks.
- No long, full-market Indonesia estimate found. Results vary by sample and method.

## How it backs a confluence in Edgewise
Hypothesis, mainly as a **tradability gate**:
- Illiquidity rank: `pct_rank(sma(abs(roc(close,1)) / (close*volume), 60), 250) < 80`, i.e. keep the more liquid four fifths of
  the stock's own history. Needs the DSL to accept `volume` in the expression (check `docs/strategy-dsl.md`).
- The IDX batch already filters by median value traded over the last 60 sessions (`src/edgewise/backtest/batch.py`, the
  "junk filter" and value buckets). The vault found filtering on value **at entry** dropped small caps that later rallied into
  liquidity and cut the gain ([[IDX 52-Week High Hold]], v5). So liquidity filters have a survivorship twist: past illiquidity
  is partly what makes a stock cheap before a rally.
- IDX lots are 100 shares. In a thin stock one lot may be a large share of the day. Size to the bar's traded value.

## In Edgewise
- Function: not built.
- Who reads it: trade-planner position-sizer (cap size to a share of average traded value), screener (liquidity rank and the
  junk filter), backtest validator (fill realism on thin names), research technicals.
- Measured on IDX: see [[2026-11-27 Quant anomalies on IDX]]

## Sources
- Amihud 2002: https://www.cis.upenn.edu/~mkearns/finread/amihud.pdf and https://archive.nyu.edu/handle/2451/27420 (checked 2026-11-27)
- Harris and Amato 2019 (named in search result): https://econpapers.repec.org/RePEc:now:jnlcfr:104.00000058 (checked 2026-11-27)
- Kurniawan and Husodo 2020: https://atlantis-press.com/proceedings/piceeba-5-20/125946742 (checked 2026-11-27)
- Cost of equity study: https://jos.unsoed.ac.id/index.php/jame/article/download/14119/6470 (checked 2026-11-27)
- McLean and Pontiff 2016: https://econpapers.repec.org/RePEc:bla:jfinan:v:71:y:2016:i:1:p:5-32 (checked 2026-11-27)
