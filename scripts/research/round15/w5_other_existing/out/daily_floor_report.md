# IDX daily book at liquidity floors (Rp 100 m, 1% risk, config/risk.yaml, one position a stock, 50 orders median)

## Design (signals before 2018): the choice among L1/L2/L3 (highest 2x return) against base
| floor | rule trades 1x | mean R | return 1x / 2x | maxDD 1x | design p5 mean R |
|---|---|---|---|---|---|
| L0 1e+08 | 2110 | 0.314 | 355.22 / 60.04 | -15.7 | 0.276 |
| L1 1e+09 | 1445 | 0.271 | 265.37 / 73.46 | -17.2 | 0.229 |
| L2 2e+09 | 1234 | 0.275 | 270.93 / 135.05 | -17.0 | 0.204 |
| base 5e+09 | 964 | 0.293 | 338.46 / 204.72 | -10.6 | 0.186 |
| L3 1e+10 | 720 | 0.236 | 132.08 / 71.06 | -13.1 | 0.147 |

chosen: base (no candidate beats it on design)

## Validation (2018 on): base, L0 coverage check, chosen
| floor | rule trades | mean R [2x] | mean % | return 1x / 2x | maxDD 1x / 2x | return p5..p95 1x |
|---|---|---|---|---|---|---|
| base 5e+09 | 1407 | 0.344 [0.183] | 4.62 | 190.31 / 146.42 | -18.4 / -22.8 | 95.64..268.17 |
| L0 1e+08 | 3036 | 0.479 [0.273] | 5.85 | 274.89 / 152.57 | -20.7 / -20.6 | 120.29..620.71 |
| L2 2e+09 | 1835 | 0.343 [0.171] | 4.57 | 278.14 / 183.66 | -25.2 / -22.2 | 70.69..391.42 |

## Trades below Rp 5 bn a session (in the 0.1 bn run, not in the 5 bn run)
| period | trades | mean R [2x] | win (BE) | PF | mean % | p5 |
|---|---|---|---|---|---|---|
| design | 2036 | 0.442 [0.048] | 33% (23%) | 1.68 | 3.98 | 0.303 |
| validation | 2818 | 0.57 [0.329] | 32% (19%) | 2.01 | 6.57 | 0.412 |

Live universe (2026-12-11): {'last_session': '2026-12-11', 'stocks_traded_20_sessions': 833, 'value20_ge_1e+08': 617, 'value20_ge_1e+09': 310, 'value20_ge_2e+09': 236, 'value20_ge_5e+09': 156, 'value20_ge_1e+10': 106}