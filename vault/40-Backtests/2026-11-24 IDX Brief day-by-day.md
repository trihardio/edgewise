---
type: backtest
strategy: "[[IDX Brief Picks]]"
symbols: [IDX liquid universe]
timeframe: 1d
period: 2022-06-01 → 2026-11-24
engine: brief replay
verdict: fail
tags: [backtest, idx, brief]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 IDX Brief day-by-day

**Verdict: FAIL** · rules `config/brief.yaml` · data: IDX daily summaries (www.idx.id), 2021-11-23 to 2026-11-24, 982 stocks · costs: buy 0.15% / sell 0.25% / 1 tick each way · lot 100

Every session from 2022-06-01 was replayed with the brief's own code: the rules saw that day's close and nothing later; entries are the next open. In-sample ends 2025-05-31; rules and thresholds were chosen there. Out-of-sample starts 2025-06-01 and was run after the rules were frozen.

## IHSG next-session range

| Band | Period | Sessions | Low held | High held | Both held |
|---|---|---|---|---|---|
| 50% | In-sample | 703 | 74.5% | 75.4% | 50.2% |
| 80% | In-sample | 703 | 89.3% | 89.5% | 78.8% |
| 50% | Out-of-sample | 359 | 74.9% | 76.3% | 51.8% |
| 80% | Out-of-sample | 359 | 90.3% | 92.2% | 82.5% |

## IHSG next-session direction

| Period | Sessions | Closed up | Always-up accuracy | Follow the US night | (sessions) |
|---|---|---|---|---|---|
| In-sample | 718 | 53.2% | 53.2% | 57.5% | 515 |
| Out-of-sample | 359 | 49.3% | 50.7% | 61.0% | 259 |

## Intraday picks

Rule: top 5 by `weak_close_flow`, value ≥ Rp20B a day, price ≥ 200; stop 0.75 ATR, target 1.5 ATR, out after 1 session(s).

**In-sample**

| Costs | Trades | Win rate | Avg return | Expectancy (R) | Profit factor | Max DD | Median days |
|---|---|---|---|---|---|---|---|
| fees + 1 tick each way | 3515 | 24.7% | -1.46% | -0.47 | 0.22 | 100.0% | 1 |
| fees only (auction fills) | 3515 | 37.9% | -0.64% | -0.24 | 0.49 | 100.0% | 1 |
| double costs | 3515 | 13.3% | -2.68% | -0.75 | 0.08 | 100.0% | 1 |

**Out-of-sample**

| Costs | Trades | Win rate | Avg return | Expectancy (R) | Profit factor | Max DD | Median days |
|---|---|---|---|---|---|---|---|
| fees + 1 tick each way | 1791 | 27.9% | -1.40% | -0.33 | 0.34 | 99.7% | 1 |
| fees only (auction fills) | 1791 | 38.8% | -0.60% | -0.16 | 0.62 | 94.4% | 1 |
| double costs | 1791 | 17.4% | -2.58% | -0.56 | 0.16 | 100.0% | 1 |

| Gate (out-of-sample) | Value | Threshold | Pass |
|---|---|---|---|
| min_trades | 1,791.00 | 100 | yes |
| min_profit_factor | 0.34 | 1.3 | no |
| max_drawdown_pct | 99.74 | 25 | no |
| min_expectancy_r | -0.33 | 0.15 | no |
| min_oos_to_is_ratio | n/a | 0.5 | no |
| must_survive_2x_costs | -0.56 | > 0 | no |
| monte_carlo_dd95_max_pct | 99.84 | 35 | no |

## Swing picks

Rule: top 3 by `priority_flow`, value ≥ Rp20B a day, price ≥ 200; stop 1.5 ATR, target 3.0 ATR, out after 10 session(s).

**In-sample**

| Costs | Trades | Win rate | Avg return | Expectancy (R) | Profit factor | Max DD | Median days |
|---|---|---|---|---|---|---|---|
| fees + 1 tick each way | 1984 | 30.9% | -1.60% | -0.40 | 0.45 | 100.0% | 7 |
| fees only (auction fills) | 1984 | 34.7% | -0.92% | -0.25 | 0.61 | 99.5% | 7 |
| double costs | 1984 | 26.2% | -2.66% | -0.61 | 0.28 | 100.0% | 7 |

**Out-of-sample**

| Costs | Trades | Win rate | Avg return | Expectancy (R) | Profit factor | Max DD | Median days |
|---|---|---|---|---|---|---|---|
| fees + 1 tick each way | 897 | 33.9% | -1.66% | -0.35 | 0.53 | 96.0% | 6 |
| fees only (auction fills) | 897 | 35.9% | -1.09% | -0.24 | 0.65 | 89.8% | 6 |
| double costs | 897 | 30.0% | -2.62% | -0.52 | 0.37 | 99.2% | 6 |

| Gate (out-of-sample) | Value | Threshold | Pass |
|---|---|---|---|
| min_trades | 897.00 | 100 | yes |
| min_profit_factor | 0.53 | 1.3 | no |
| max_drawdown_pct | 95.98 | 25 | no |
| min_expectancy_r | -0.35 | 0.15 | no |
| min_oos_to_is_ratio | n/a | 0.5 | no |
| must_survive_2x_costs | -0.52 | > 0 | no |
| monte_carlo_dd95_max_pct | 97.81 | 35 | no |

## Risk map: what each tier did next (gross, close to close)

| Tier | Period | 5 sessions | Fell (5) | 10 sessions | Fell (10) |
|---|---|---|---|---|---|
| priority | In-sample | -0.31% | 51.7% | -0.71% | 54.6% |
| speculative | In-sample | -0.20% | 52.1% | -0.53% | 54.4% |
| wait | In-sample | -0.14% | 50.6% | -0.16% | 51.8% |
| defensive | In-sample | -0.36% | 51.4% | -0.60% | 53.8% |
| priority | Out-of-sample | -0.25% | 52.6% | -0.34% | 54.8% |
| speculative | Out-of-sample | +0.31% | 52.8% | +0.23% | 55.0% |
| wait | Out-of-sample | +0.01% | 51.9% | +0.22% | 54.1% |
| defensive | Out-of-sample | -0.59% | 52.7% | -1.04% | 54.3% |

## Ranking families compared (in-sample only, fees + 1 tick)

| Kind | Family | Trades | Win rate | Avg return | Expectancy (R) | By year (R) |
|---|---|---|---|---|---|---|
| intraday | `weak_close_flow` | 3515 | 24.7% | -1.46% | -0.47 | 2022:-0.47 2023:-0.47 2024:-0.50 2025:-0.37 |
| intraday | `reversal_flow` | 3540 | 24.0% | -1.28% | -0.49 | 2022:-0.49 2023:-0.51 2024:-0.49 2025:-0.38 |
| intraday | `priority_flow` | 3117 | 19.0% | -1.40% | -0.62 | 2022:-0.60 2023:-0.65 2024:-0.63 2025:-0.45 |
| intraday | `breakout_quality` | 1831 | 22.2% | -1.62% | -0.55 | 2022:-0.58 2023:-0.55 2024:-0.55 2025:-0.49 |
| intraday | `deep_pullback` | 2528 | 30.6% | -1.35% | -0.27 | 2022:-0.24 2023:-0.30 2024:-0.28 2025:-0.26 |
| intraday | `institutional` | 3585 | 19.6% | -1.23% | -0.59 | 2022:-0.51 2023:-0.66 2024:-0.61 2025:-0.47 |
| intraday | `institutional_dip` | 3584 | 21.7% | -1.15% | -0.52 | 2022:-0.42 2023:-0.57 2024:-0.57 2025:-0.41 |
| swing | `weak_close_flow` | 2114 | 33.1% | -2.05% | -0.31 | 2022:-0.43 2023:-0.24 2024:-0.29 2025:-0.32 |
| swing | `reversal_flow` | 2124 | 34.3% | -1.54% | -0.31 | 2022:-0.36 2023:-0.31 2024:-0.29 2025:-0.25 |
| swing | `priority_flow` | 1984 | 30.9% | -1.60% | -0.40 | 2022:-0.38 2023:-0.42 2024:-0.37 2025:-0.42 |
| swing | `breakout_quality` | 1408 | 32.7% | -1.47% | -0.31 | 2022:-0.40 2023:-0.29 2024:-0.35 2025:+0.01 |
| swing | `deep_pullback` | 1744 | 35.1% | -2.80% | -0.22 | 2022:-0.29 2023:-0.21 2024:-0.16 2025:-0.24 |
| swing | `institutional` | 2154 | 33.1% | -1.32% | -0.35 | 2022:-0.13 2023:-0.40 2024:-0.37 2025:-0.51 |
| swing | `institutional_dip` | 2154 | 35.1% | -1.19% | -0.29 | 2022:-0.17 2023:-0.33 2024:-0.29 2025:-0.42 |

## Research log

What was tested before the rules were frozen, all on the in-sample period (June 2022 to May 2025) unless a line
says otherwise. Scripts: `scripts/research/idx_brief/` (r1 to r10). Costs: buy 0.15%, sell 0.25%, one tick of
slippage each way unless stated. "Liquid" = median value traded ≥ Rp10B a day, price ≥ Rp100.

**1. Where the day's return comes from (r1, r2, r4, r6).** For liquid stocks the open-to-close move averages −0.19%
(Yahoo list) or −0.10% (exchange data, delisted names included), while the overnight gap averages +0.14%. On hourly
bars the day's high falls in the first hour on 64% of stock-days and the low on 54%. Buying the open buys the top of
the day on average. One IDX tick is 0.44% of the price at the median, so a round trip with fees and one tick each way
costs about 1.3%.

**2. Ranking by one feature or a mix, buy next open, sell next close (r1, r2).** Rank correlations with the next
open-to-close move: yesterday's return −0.05, close location −0.04 to −0.05, ATR −0.04 to −0.06, 20-session money
flow +0.03 to +0.04, all stable by year. The best mix (weak close plus inflow) earned +0.2% gross on its top five,
−0.2% after fees alone, −1.2% with slippage. Momentum and breakout-with-volume ranks were the worst (−0.4% to −0.6% gross).

**3. Dip-buying with limit orders (r3).** A limit 0.5, 1 or 1.5 ATR under the close, sold at the close or the next
open: −0.3% to −0.6% per fill after fees. The fills are the days that keep falling.

**4. Gap-down bounce (r3, r4, r5).** A stock opening 3% or more below the prior close looked like +1.0% net until
the exit was modelled honestly: about 1 in 4 of those days stays locked at the lower price limit, where there is no
buyer to sell to. Holding until it unlocks turns it into −0.9% on average with a worst case of −71%. Only "a 3% gap
after a normal day" stayed positive (+0.33%, 56% wins) and it faded year by year (+1.3, +0.9, +0.5, −0.9).

**5. Overnight: buy the close, sell the next open (r6).** Costs only fees (both are auctions). All liquid: −0.26%.
Strong closers that could actually be bought: +0.1% to +0.3%, wins 46% to 53%. Stocks closing at the upper limit
gap up +3.5% the next morning 79% of the time, but nobody sells at the limit, so they cannot be bought.

**6. Swing, 5 to 40 sessions (r3, r5, r7).** In the liquid universe and in the 50 or 100 largest stocks: breakouts
with volume, pullbacks in an uptrend, deep pullbacks, 60- and 120-session momentum, low volatility, price above
average cost, inflow, trend filters and an index filter (IHSG above MA20). Nothing had a stable positive return
after fees; win rates sat between 39% and 48%. The universe itself fell: an equal-weight basket of liquid stocks
lost 31% in-sample while the IHSG was flat (+0.4%).

**7. Foreign flow, trade size and foreign share from the exchange's summaries (r9).** Foreign net buying over 5 or
20 sessions did not predict the next 1 to 10 sessions (rank correlation −0.02 to +0.01; heavy net buying −0.61% at
5 sessions against −0.74% for all). The share of trading done by foreigners did separate stocks: the lowest tenth
lost 2.3% over 10 sessions against 0.5% for the highest, a reason to avoid retail-only names, not a way to make
money. For the index, a day of foreign net buying above 3% of value was followed by an up day 55.8% of the time,
net selling 50.9%.

**8. IHSG next-day direction (r5).** A walk-forward logistic model on the day's own move, breadth, Asia's close and
the previous US session scored 48.4% at the close, below always saying "up" (53.8%). With the overnight US close
added it scored 55.4% (58.1% on its confident days). The plain rule "follow the sign of the S&P 500's night"
scored 57.5% in-sample and 60.9% out of sample.

**9. Ten ranking families through the brief's own simulator (the table above).** All negative in-sample: intraday
−0.47R to −0.65R, swing −0.28R to −0.38R per trade. The frozen rules are the deck's own logic for swing
(`priority_flow`) and weak closers with inflow for intraday (`weak_close_flow`); `deep_pullback` was 0.1R less bad
for swing but picks stocks the risk map marks defensive, and the difference does not change the verdict.

**10. Switching the picks off after a bad US night (r10).** Tested after freezing, both periods shown: the picks
lose in every S&P 500 bucket (intraday −0.29R to −0.51R, swing −0.20R to −0.48R), because the open already carries
the night's move. No gate was added.

**What did hold up.** The next-session range for the IHSG: built to hold 80% of sessions, it held 78.8% in-sample
and 82.4% out of sample. The US-night table for the index. The avoid signals: high ATR, far above MA20, low foreign
share.

**Not tested, and why.** Anything needing the order book, the running trade or broker codes (paid data). Intraday
entries after the first hour with hourly stops (hourly bars cover two years and the first-hour effect, −0.14%, is a
tenth of the cost). Short selling (not available to a retail cash account). Buying strong stocks during the session
before they lock at the upper limit: it needs live intraday data and is the classic pump chase.

Related: [[IDX Brief Picks]] · [[IDX]] · [[Data Sources]] · [[Decision Log]]
