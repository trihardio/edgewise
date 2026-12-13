# Round 15 W2: altcoin perp low-timeframe rules with cross-coin information (report, 2026-12-13)

## Verdict
**No rule passes. Nothing goes to paper.** 34 versions in three families (plus family-4 gates) were tested on 555
point-in-time top-100 Binance alt perps, 15m and 1h bars, 2020-10 to 2026-10. One version passed every design check
and both controls: **V33**, a limit-entry long on altcoins that lagged a 4-sigma BTC 15m up-impulse, only in the fast
bear. Its single validation read **failed**. It made +0.161R a placed order (+0.056R at 2x costs), but -0.448R without
its best 10 days. One day (2025-03-02, the US crypto-reserve post) gave 66R against a 47R total. It was positive in only
1 of the 2 validation years it traded (2025 +0.641R, 2026 -0.175R).
- **F1 (lead-lag)** is the only family with information. Its ungated market and stop-entry versions catch up +0.15%
  to +0.26% gross a trade within 2-4h (V01, V03, V06, V19, V26). That is below the 0.30% round trip, so the killer is **List F 4** (costs). Its state-gated finalist dies of
  **F2** (a few days carry the mean), **F5** (2026 negative) and **F12** (21 validation event days).
- **F2 (volume shock with taker flow)** continuation is worse than both random controls. Design: -0.154R against
  -0.105R, gross -0.44% a trade. The fade had 10 (vz 4) or 77 (vz 3) design trades, all negative. Killers: **F4** and
  **F12**. The sign agrees with the daily volume-reversal literature, so a shock is not continuation information.
- **F3 (dispersion, beta-hedged)** has zero gross either way: momentum -0.06%, reversal +0.05% a trade, against 0.47%
  hedged costs. It is negative in every regime, volatility, side and year cell, so no gate qualifies. Killer: **F4**,
  with no information to pay it.
- **Family 4 gates** are design-only.
  - Low BTC volatility alone (V20, V21) lifts F1 to +0.048/+0.022R at 1x, but both stay negative at 2x.
  - Joined with long only (V32, V34, fitted to design cells), it reaches +0.024/+0.060R at 2x. Both fail the
    bootstrap (5th percentile -0.036/-0.031R).
  - The fast-bear gate is the V33 story above.
  - No shared-regime gate was run. The only positive shared cell in round 1 was V06 bull (+0.007R on 1,855 trades),
    which is -0.098R at 2x.

## Prereg and deviations
`PREREG.md` (sha256 in `PREREG.sha256`) was written before any signal or return. The round 2 and 2b version lists are
in `ROUND2.md` and `ROUND2b.md`, each hashed before its numbers were computed. The deviations are in `DEVIATIONS.md`:
- D1: F1 gap of at least 1.2%, a cost attack not in the prereg's move list.
- D2: V27 long only, chosen after seeing the design side split.
- D3: a cosmetic `reason` flag on unfilled F3 limits.
V32-V34 are combinations fitted to design cells, and they are labelled as such (List F 6).

Splits are design (before 2023-01-01) and validation (2023-01-01 to 2026-10-31). The validation years were read by
earlier rounds for other rules. Following the prereg, only the finalist V33 was read on validation. F2 and F3
validation stays unread.

## Data and method
- **Universe:** `perp_members_100.json`, monthly, known at the month start. It excludes BTC, ETH and `not_a_coin`.
  That gives 555 coins and 6,937 member months. It is Binance only: the archive set has no Bybit bars.
- **15m bars:** the shared 60-coin set leans to survivors. It was picked by member-month count before 2025 and covers
  only 57% of design and 37% of validation member months. `fetch15.py` added 499 coins and 5,241 coin-months from
  data.binance.vision, cached in `data/perp_15m/` (744 MB, git-ignored by `*.parquet`).
- **Bar sanity** (`out/sanity.md`): filled bars at most 0.011% a year, no flat bars, no zero opens, no member month
  without data. 15m bars rebuilt into 1h match `perp_1h` exactly on 281,462 hours of 20 coins. ALPACAUSDT has no
  traded 15m bar in its member months.
- **Simulator** (`sim.py`): reconciled with `edgewise.backtest.engine.run` on 3 coins in 2022 (`out/reconcile.md`).
  Market entry, stop entry, break-even and 50% partial match: same trades, same exit bars, max |R diff| 7e-16. The
  limit entry differs by design and is stricter than the engine. It fills only through the limit by one tick, and
  charges the maker fee where the engine fills on a touch at the taker fee.
- **Costs** (fixed): taker 0.05% plus 10 bps slippage a side, BTC hedge 0.05% plus 2 bps. Funding is the real series
  at every stamp. The flat 0.01%/8h fallback covers 0.35-0.65% of trades (BNX, ICP and TLM gaps). 2x costs double fees
  and slippage; funding stays real.
- **Causality** (`out/causality.txt`): passes on truncated data. That covers 2 cases for F1/F2 (15m and 1h features,
  beta) and 3 for the F3 panel (R4, R24, beta, residual std, last funding).
- **Web evidence:** abstracts and search summaries only. No PDF reader is installed, so full texts were not read.
  - Kurihara & Matsumoto 2026, *Asia-Pacific Financial Markets*, DOI 10.1007/s10690-026-09589-z
    ([t2r2](https://t2r2.star.titech.ac.jp/rrws/file/CTT100941776/ATD100000413/)): BTC-to-alt transmission at
    1-minute frequency, strongest in small caps.
  - CBS thesis ([link](https://research-api.cbs.dk/ws/portalfiles/portal/59795067/612646_High_Frequency_Lead_Lag_Relationships_in_The_Bitcoin_Market.pdf)):
    lead-lag of up to about 15 seconds.
  - Asymmetric transmission, BTC falls hitting alts harder ([MDPI JRFM 16/1/41](https://mdpi.com/1911-8074/16/1/41)).
  - Shen, Urquhart & Wang 2022, intraday time-series momentum ([Reading](https://centaur.reading.ac.uk/100181)).
  - Caporale & Plastun, hourly momentum on abnormal-return days
    ([CESifo 7917](https://econpapers.repec.org/RePEc:ces:ceswps:_7917)).
  - Bianchi, Babiak & Dickerson, daily volume-conditioned reversal in low-volume coins
    ([Riksbank WP 413](https://www.riksbank.se/globalassets/media/rapporter/working-papers/2022/no.-413-trading-volume-and-liquidity-provision-in-cryptocurreny-markets.pdf)).
  - Cross-sectional crypto momentum weak, short-term reversal dominant
    ([Erasmus thesis](https://thesis.eur.nl/pub/59629/Final_Thesis_Draft_494850-1-.pdf),
    [NBER w25882](https://www.nber.org/papers/w25882.pdf)).

  What we measured fits these papers. The lag lives in seconds to minutes, so little survives a 15m bar and a 0.30%
  round trip. Volume shocks do not continue.

## Every version
Design numbers for all 34 versions; validation only for V33 (PREREG finalist rule).
- `placed`: orders, with unfilled limit and stop orders counted at 0R; `fill%` is the fill rate.
- `win%` and `be_win%`: win rate on filled trades, and the break-even win rate.
- `boot5`: day-clustered bootstrap 5th percentile of the mean R.
- `net%` and `gross%`: per filled trade, after and before costs.
- `R_*`: mean R by shared regime, fast bear and year.
- F1/F2 versions plan a 2R target (3R from a limit fill). F3 has no target: time or stop exit only.

Versions (E1 = market at the next open, E2 = limit with fill-through, E3 = stop entry):
- **F1, 15m unless marked:**
  - Round 1: V01 k4 E1 H8; V02 k4 E2 (0.25 of the stop, 2 bars); V03 k4 E3 (2 bars); V04 k3 E1; V05 k4 E1 H4;
    V06 on 1h, k3, gap at least 0.9%, H4.
  - Round 2: V17 = V06 with H8; V18 = V02 on ranks 41-100; V19 = V01 on ranks 41-100; V20 = V02 at low BTC vol;
    V21 = V03 at low BTC vol; V22 = V01 in fast bear; V23 = V02 with break-even at 1R; V24 = V02 with k5;
    V25 = V02 with a gap of at least 1.2%; V26 = V01 with a gap of at least 1.2%; V27 = V02 long only.
  - Round 2b: V32 = V02 long, low vol; V33 = V02 long, fast bear; V34 = V32 with a gap of at least 1.2%.
- **F2:** V07-V09 continuation E1/E2/E3 (E2 at the bar midpoint, live 4 bars); V10-V12 fade E1/E2/E3; V28/V29 =
  fade E1/E2 with vz at least 3.
- **F3, 1h hedged:** V13 momentum E1; V14 momentum E2; V15 reversal E1; V16 funding-adjusted strength E1;
  V30 = V15 with H12; V31 = V14 with H12. F3 has no stop entry: a hedged basket has no trigger level.

| ver | fam | entry | split | placed | fill% | days | win% | be_win% | meanR | meanR_2x | PF | PF_2x | boot5 | net% | gross% | R_bull | R_mixed | R_bear | R_fastbear | R_2020 | R_2021 | R_2022 | R_2025 | R_2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V01 | F1 | E1 | design | 4939 | 100 | 247 | 43.65 | 48.85 | -0.088 | -0.255 | 0.811 | 0.55 | -0.188 | -0.092 | 0.212 | -0.086 | -0.295 | -0.041 | 0.057 | -0.157 | -0.06 | -0.087 | nan | nan |
| V02 | F1 | E2 | design | 5020 | 59.72 | 247 | 38.46 | 43.16 | -0.064 | -0.139 | 0.823 | 0.659 | -0.147 | -0.14 | 0.03 | -0.038 | -0.25 | -0.05 | 0.002 | -0.042 | -0.067 | -0.073 | nan | nan |
| V03 | F1 | E3 | design | 5068 | 55.07 | 247 | 42.74 | 49.13 | -0.059 | -0.162 | 0.773 | 0.5 | -0.124 | -0.151 | 0.168 | -0.025 | -0.156 | -0.079 | -0.014 | 0.001 | -0.037 | -0.125 | nan | nan |
| V04 | F1 | E1 | design | 11969 | 100 | 442 | 38.36 | 47.82 | -0.179 | -0.38 | 0.679 | 0.444 | -0.245 | -0.247 | 0.051 | -0.187 | -0.312 | -0.14 | -0.055 | -0.331 | -0.113 | -0.191 | nan | nan |
| V05 | F1 | E1 | design | 4989 | 100 | 247 | 40.13 | 50.94 | -0.148 | -0.317 | 0.646 | 0.4 | -0.231 | -0.24 | 0.066 | -0.17 | -0.238 | -0.099 | -0.029 | -0.267 | -0.089 | -0.158 | nan | nan |
| V06 | F1 | E1 | design | 3649 | 100 | 224 | 43.44 | 46.39 | -0.044 | -0.159 | 0.888 | 0.656 | -0.149 | -0.144 | 0.153 | 0.007 | -0.136 | -0.09 | -0.095 | 0.003 | 0.016 | -0.15 | nan | nan |
| V07 | F2 | E1 | design | 146 | 100 | 128 | 33.56 | 43.87 | -0.154 | -0.245 | 0.646 | 0.497 | -0.269 | -0.718 | -0.444 | -0.108 | -0.38 | -0.158 | -0.131 | 0.156 | -0.279 | -0.162 | nan | nan |
| V08 | F2 | E2 | design | 147 | 44.22 | 128 | 35.38 | 48.82 | -0.112 | -0.153 | 0.574 | 0.475 | -0.221 | -0.326 | -0.157 | -0.012 | -0.391 | -0.155 | -0.216 | 0.307 | -0.243 | -0.168 | nan | nan |
| V09 | F2 | E3 | design | 145 | 77.93 | 128 | 34.51 | 46.24 | -0.137 | -0.205 | 0.613 | 0.486 | -0.235 | -0.806 | -0.51 | -0.107 | -0.198 | -0.153 | -0.093 | 0.009 | -0.195 | -0.141 | nan | nan |
| V10 | F2 | E1 | design | 10 | 100 | 10 | 30 | 39.25 | -0.161 | -0.304 | 0.663 | 0.492 | -0.654 | -0.092 | 0.334 | 0.095 | nan | -0.756 | -0.52 | nan | -0.059 | -0.568 | nan | nan |
| V11 | F2 | E2 | design | 10 | 50 | 10 | 40 | 57.16 | -0.17 | -0.23 | 0.5 | 0.413 | -0.573 | -0.427 | -0.256 | 0.092 | nan | -0.782 | -0.592 | nan | -0.068 | -0.581 | nan | nan |
| V12 | F2 | E3 | design | 10 | 50 | 10 | 40 | 45.16 | -0.042 | -0.076 | 0.81 | 0.679 | -0.39 | -0.269 | -0.012 | -0.06 | nan | 0 | -0.051 | nan | -0.053 | 0 | nan | nan |
| V13 | F3 | E1 | design | 15146 | 100 | 557 | 39.39 | 48.88 | -0.098 | -0.179 | 0.68 | 0.499 | -0.11 | -0.53 | -0.059 | -0.066 | -0.104 | -0.124 | -0.133 | -0.085 | -0.076 | -0.126 | nan | nan |
| V14 | F3 | E2 | design | 17651 | 64.77 | 557 | 42.94 | 48.84 | -0.042 | -0.08 | 0.788 | 0.638 | -0.053 | -0.323 | 0.019 | -0.022 | -0.037 | -0.06 | -0.078 | -0.034 | -0.027 | -0.061 | nan | nan |
| V15 | F3 | E1 | design | 15448 | 100 | 557 | 45.93 | 52.58 | -0.068 | -0.15 | 0.766 | 0.558 | -0.081 | -0.426 | 0.048 | -0.066 | -0.05 | -0.073 | -0.026 | -0.088 | -0.054 | -0.078 | nan | nan |
| V16 | F3 | E1 | design | 14679 | 100 | 557 | 40.66 | 49.23 | -0.084 | -0.168 | 0.707 | 0.508 | -0.096 | -0.453 | 0.02 | -0.042 | -0.105 | -0.115 | -0.116 | -0.054 | -0.062 | -0.117 | nan | nan |
| V17 | F1 | E1 | design | 3602 | 100 | 224 | 41.39 | 43.34 | -0.037 | -0.151 | 0.923 | 0.721 | -0.153 | -0.126 | 0.171 | 0.003 | -0.014 | -0.089 | -0.126 | -0.016 | 0.028 | -0.134 | nan | nan |
| V18 | F1 | E2 | design | 2843 | 58.56 | 219 | 38.92 | 43.08 | -0.056 | -0.129 | 0.842 | 0.676 | -0.144 | -0.073 | 0.097 | -0.034 | -0.199 | -0.041 | 0.024 | -0.067 | -0.059 | -0.047 | nan | nan |
| V19 | F1 | E1 | design | 2799 | 100 | 219 | 44.23 | 49.02 | -0.081 | -0.244 | 0.825 | 0.563 | -0.183 | -0.043 | 0.257 | -0.087 | -0.255 | -0.031 | 0.089 | -0.277 | -0.046 | -0.067 | nan | nan |
| V20 | F1 | E2 | design | 1914 | 57.31 | 127 | 47.4 | 43.5 | 0.048 | -0.031 | 1.171 | 0.906 | -0.068 | 0.234 | 0.405 | 0.139 | -0.01 | -0.054 | -0.002 | 0.583 | 0.022 | -0.08 | nan | nan |
| V21 | F1 | E3 | design | 1908 | 56.92 | 127 | 48.34 | 46.19 | 0.022 | -0.096 | 1.09 | 0.686 | -0.088 | 0.168 | 0.49 | 0.152 | -0.229 | -0.073 | 0.106 | 0.633 | 0.009 | -0.159 | nan | nan |
| V22 | F1 | E1 | design | 839 | 100 | 55 | 49.11 | 45.81 | 0.057 | -0.094 | 1.142 | 0.803 | -0.181 | 0.381 | 0.684 | -0.233 | 0.078 | 0.138 | 0.057 | nan | -0.065 | 0.118 | nan | nan |
| V23 | F1 | E2 | design | 5025 | 59.76 | 247 | 43.32 | 50.17 | -0.08 | -0.156 | 0.759 | 0.584 | -0.161 | -0.17 | 0.005 | -0.057 | -0.261 | -0.063 | -0.016 | -0.054 | -0.084 | -0.09 | nan | nan |
| V24 | F1 | E2 | design | 2620 | 58.55 | 130 | 41.4 | 45.49 | -0.049 | -0.11 | 0.847 | 0.694 | -0.173 | -0.111 | 0.061 | 0.014 | -0.235 | -0.085 | -0.148 | -0.015 | -0.015 | -0.119 | nan | nan |
| V25 | F1 | E2 | design | 4297 | 59.74 | 231 | 38.8 | 43.42 | -0.06 | -0.123 | 0.826 | 0.682 | -0.155 | -0.149 | 0.022 | -0.048 | -0.275 | -0.017 | 0.028 | -0.075 | -0.067 | -0.04 | nan | nan |
| V26 | F1 | E1 | design | 4225 | 100 | 231 | 44.47 | 49.28 | -0.078 | -0.216 | 0.824 | 0.586 | -0.185 | -0.088 | 0.215 | -0.076 | -0.303 | -0.017 | 0.059 | -0.16 | -0.049 | -0.072 | nan | nan |
| V27 | F1 | E2 | design | 3803 | 55.43 | 165 | 45.21 | 42.52 | 0.033 | -0.036 | 1.115 | 0.891 | -0.062 | 0.314 | 0.484 | 0.067 | -0.101 | 0.024 | 0.31 | 0.032 | 0.06 | -0.012 | nan | nan |
| V28 | F2 | E1 | design | 77 | 100 | 59 | 32.47 | 46.83 | -0.244 | -0.417 | 0.546 | 0.371 | -0.455 | -0.618 | -0.29 | -0.149 | -0.819 | -0.126 | -0.148 | -0.102 | -0.318 | -0.151 | nan | nan |
| V29 | F2 | E2 | design | 77 | 50.65 | 59 | 38.46 | 42.65 | -0.053 | -0.134 | 0.84 | 0.659 | -0.271 | 0.105 | 0.275 | -0.053 | 0.042 | -0.091 | -0.519 | -0.001 | -0.057 | -0.054 | nan | nan |
| V30 | F3 | E1 | design | 12538 | 100 | 556 | 48.2 | 52.57 | -0.043 | -0.102 | 0.84 | 0.662 | -0.057 | -0.375 | 0.098 | -0.052 | -0.022 | -0.04 | -0.012 | -0.083 | -0.035 | -0.043 | nan | nan |
| V31 | F3 | E2 | design | 14869 | 63.58 | 556 | 43.07 | 48.64 | -0.037 | -0.064 | 0.799 | 0.681 | -0.048 | -0.407 | -0.064 | -0.012 | -0.036 | -0.059 | -0.064 | -0.013 | -0.025 | -0.058 | nan | nan |
| V32 | F1 | E2 | design | 1548 | 57.49 | 74 | 51.24 | 43.17 | 0.097 | 0.024 | 1.383 | 1.082 | -0.036 | 0.362 | 0.533 | 0.182 | -0.021 | 0.004 | 0.079 | 0.586 | 0.056 | -0.043 | nan | nan |
| V33 | F1 | E2 | design | 543 | 46.96 | 38 | 60 | 31.44 | 0.31 | 0.264 | 3.27 | 2.71 | 0.076 | 2.369 | 2.543 | 0.373 | 0.058 | 0.346 | 0.31 | nan | 0.152 | 0.382 | nan | nan |
| V33 | F1 | E2 | validation | 294 | 75.85 | 21 | 40.36 | 33.58 | 0.161 | 0.056 | 1.339 | 1.103 | -0.214 | 0.762 | 0.934 | 0.722 | 0 | -0.113 | 0.161 | nan | nan | nan | 0.641 | -0.175 |
| V34 | F1 | E2 | design | 1272 | 59.35 | 71 | 53.24 | 42.84 | 0.123 | 0.06 | 1.52 | 1.225 | -0.031 | 0.432 | 0.603 | 0.211 | -0.025 | -0.005 | 0.033 | 0.692 | 0.075 | -0.091 | nan | nan |

The best design versions by bootstrap 5th percentile:
- F1: V33 +0.076, then V34 -0.031 and V32 -0.036.
- F2: V08 -0.221.
- F3: V31 -0.048.

Trades a year (filled, over the split's length):
- V33: design 113 (255 in 2.25 years), validation 58 (223 in 3.83 years). They come in bursts on a few crash days.
- F1 ungated: about 2,200 a year (V01).
- F3: about 6,700 a year.

## Controls (200 draws each; "beaten" = real mean above the 95th percentile of control means)

| version, split | real meanR | random (a): mean / p95 | shifted 1-7 days (b): mean / p95 | beaten |
|---|---|---|---|---|
| V07 F2c, design | -0.154 | -0.105 / -0.006 | -0.105 / -0.020 | no, worse than both |
| V33, design | +0.310 | -0.069 / -0.016 | -0.011 / +0.034 | both |
| V33, validation | +0.161 | -0.094 / +0.007 | -0.125 / -0.029 | both |

Controls ran for V33, the finalist, and for V07, to check whether the F2 signal carries any information. Every other version failed a design check before controls mattered. `controls3.py` (the F3 hedged controls) was written but not needed, because no F3 version passed design. V33 beats its controls in both splits. Its mean still comes from a handful of crash-bounce days, so beating a random
entry is not enough.

## V33 validation, by cell (the one read)
- **Overall:** 294 orders placed, 223 filled (75.9%), on 21 days. Win 40.4% against a break-even 33.6%.
- **R:** +0.161R (2x costs +0.056R), PF 1.34 (2x 1.10), bootstrap 5th percentile -0.214R.
- **Concentration:** +0.101R without the best 3 coins (GUA, AI16Z, GOAT); -0.448R without the best 10 days.
- **By year:** 2025 +0.641R (121 orders), 2026 -0.175R (173). No trades in 2023 or 2024.
- **By shared regime:** bear -0.113R (196), bull +0.722R (96).

Design for comparison: 543 orders placed, 255 filled (47.0%), on 38 days. Win 60.0% against a break-even 31.4%.
+0.310R (2x +0.264R), PF 3.27. Without the best 10 days it is -0.083R: 2022-06-14 gave 85R of 168R, 2022-02-04 35R
and 2021-05-19 32R.

## Validation pass rule for V33
| check | result |
|---|---|
| trades >= 30 | 294 placed / 223 filled: **pass** |
| mean R > 0, 1x and 2x | +0.161 / +0.056: **pass** |
| PF >= 1.1 | 1.34: **pass** |
| positive without best 3 coins | +0.101: **pass** |
| positive without best 10 days | -0.448: **FAIL** |
| beats the in-regime random control | +0.161 > p95 +0.007: **pass** |
| positive in 3 of the validation years it traded | 1 of 2 (2025 +, 2026 -): **FAIL** |

**Paper-route verdict: V33 fails. It is not eligible**, because rules that failed a held-back look stay out.

## Monte Carlo (V33, day-clustered, 5,000 draws; 5th / 50th / 95th percentile)
| split, costs | mean R | total R | max DD at 0.25% | max DD at 1% | P(-5R before +5R) |
|---|---|---|---|---|---|
| design 1x | 0.083 / 0.294 / 0.551 | 35.5 / 157.5 / 341.1 | 0.9 / 2.6 / 5.8% | 2.8 / 7.9 / 20.3% | 0.23 |
| design 2x | 0.04 / 0.25 / 0.50 | 17.6 / 132.1 / 309.4 | 1.2 / 3.3 / 7.3% | 3.4 / 10.1 / 26.1% | 0.28 |
| validation 1x | -0.222 / 0.143 / 0.472 | -52.1 / 40.5 / 183.3 | 2.3 / 7.4 / 17.5% | 7.1 / 25.0 / 65.6% | 0.43 |
| validation 2x | -0.35 / 0.04 / 0.39 | -85.1 / 10.6 / 148.2 | 3.4 / 10.6 / 24.9% | 10.5 / 36.5 / 93.7% | 0.58 |
| all 1x | 0.052 / 0.247 / 0.446 | 36.0 / 205.2 / 426.4 | 2.6 / 6.1 / 13.8% | 6.4 / 17.0 / 46.4% | 0.35 |

## Demo account (V33)
Setup:
- 100,000 USDT, fixed risk on the starting equity.
- `config/risk.yaml` limits: open risk at most 5%, no new entry on a day with 3% realized loss, 15% drawdown halt.
- One position per coin. Same-time entries put in random order, 200 shuffles (5th / 50th / 95th percentile shown).
- Notional is the mean position size as a share of equity.

| split | risk, costs | total % | max DD % | trades taken | skipped (open risk / day loss) | halt | shuffles total % | notional |
|---|---|---|---|---|---|---|---|---|
| design | 0.25%, 1x | +30.4 | 3.9 | 220 | 35 / 0 | none | 29.3 / 30.5 / 31.8 | 14% |
| design | 0.25%, 2x | +25.1 | 4.5 | 220 | 35 / 0 | none | 24.0 / 25.2 / 26.5 | 14% |
| design | 1%, 1x | +44.8 | 14.3 | 129 | 126 / 0 | none | 33.5 / 48.6 / 58.2 | 57% |
| design | 1%, 2x | +31.7 | 16.1 | 128 | 117 / 10 | 2021-12-11 | 20.4 / 35.2 / 45.0 | 57% |
| validation | 0.25%, 1x | +7.6 | 7.8 | 181 | 42 / 0 | none | 6.8 / 8.8 / 11.1 | 20% |
| validation | 0.25%, 2x | +1.0 | 11.0 | 181 | 42 / 0 | none | 0.1 / 2.2 / 4.4 | 20% |
| validation | 1%, 1x | +2.4 | 16.7 | 108 | 83 / 32 | 2026-06-03 | 3.7 / 16.8 / 27.3 | 81% |
| validation | 1%, 2x | -14.5 | 27.6 | 106 | 77 / 40 | 2026-03-02 | -11.8 / 0.6 / 12.3 | 81% |

The validation equity rests on 2025-03-02 and then gives back in 2026.

## The finalist's exact rule (V33, failed; for the record)
Code:
- Signals: `fam15.f1_signals(f, d, k=4, gmin=0.006)` on `fam15.prepare(sym, "15m")`.
- Gates: `run15.gate_mask` with `side_in=[1]` and `fast_in=[1]`.
- Exits: `sim.walk(..., etype="E2", H=8, live=2, lim_off=0.25*dist, target_r=2)`.

In words: at the close of a 15m bar, when all of these hold:
- the coin is in that month's top-100 perps;
- BTC's 30-day daily return to yesterday's close is below -15%;
- BTC's 15m log return is at least 4 times the std of its previous 672 returns;
- the alt moved at most 30% of beta x BTC's move, with beta from 720 hours (0.3-3);
- the gap is at least 0.6%;

then place a buy limit 0.25 x gap below the close, live 2 bars and filled only through the limit. The stop is
gap x close below the signal close, the target is 2 x the gap above it, and the trade exits at the open 8 bars after
the fill. The DSL cannot express it today: it needs `btc_impulse`, `beta_btc` and `fast_bear` (spec in `changes.md`).

## What could not be tested, and why
- Bybit perps: the archive set has Binance only.
- 1-5 minute resolution, where the literature puts the lag: no 5m or 1m alt bars on disk. Fetching them for 555
  coins would be about 2 GB or more.
- Maker (limit) exits: the brief fixes taker costs on exits, so they were not modelled.
- F2/F3 validation: not read under the prereg (no F2/F3 version passed design).
- Liquidation and OI proxies per alt: only BTC has 5-minute OI on disk.
- The V33 mechanism (crash-bounce catch-up) has only 59 event days across 2021-2026. That is too few to tell a lasting
  effect from three news days.

## Data faults and bugs found
1. The shared 15m set (`data/cache/binance_vision/perp_15m`) is survivor-leaning (chosen by member months before
   2025): 57% / 37% coverage of design / validation member months. Fixed here by the PIT fetch.
2. `btc()` in the DSL reads Binance **spot** BTCUSDT; this study used the BTC **perp**. Small, but a live version
   would differ.
3. The live crypto scan requests 499 candles (`scan.BARS`). A 672-bar 15m volatility window and a 720-hour beta do
   not fit in one request.
4. The engine's limit entries fill on a touch and pay the taker fee. The round 15 brief asks for fill-through plus
   maker. The engine's crypto stop entry uses tick 0. Both are noted; this simulator is the stricter one.
5. Engine funding is flat and prorated by hours held. Real stamps were used here (0.35-0.65% of trades fell back to
   flat).
6. My own bug, fixed before any result: the first dedup let an unfilled stop order block one bar too long. Found by
   the engine reconciliation (E3 1,428 vs 1,493 trades), and then matched exactly.
7. ALPACAUSDT: in the PIT list, but no traded 15m bar in its member months.
8. The F3 panel cache (655 MB `.npz`, not git-ignored) was deleted after use, so a "release" commit cannot pick it
   up. `fam3.panel()` rebuilds it in about 4 minutes.

Versions used: 34 of 40. Files are in `scripts/research/round15/w2_alts_ltf/`. The main scripts are `common.py`,
`fam15.py`, `fam3.py`, `sim.py`, `run15.py`, `evaluate.py`, `controls.py`, `controls3.py`, `mc_demo.py`,
`reconcile.py`, `causal.py`, `causal3.py`, `diag.py`, `table.py` and `final_v33.py`. Tables are in `out/`.
