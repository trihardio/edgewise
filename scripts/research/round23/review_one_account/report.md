# Review of lab one_account: spare coin money in Treasury bills (25 December 2026)

**Verdict: HOLDS. The gain is real and small, and it is arithmetic, not an edge. Steady about +1.1 points of plan a year, aggressive about +0.5. A fixed bank fee, which the lab left out, eats much of it in a small account.**

I read the lab's report first, then wrote my own ledger before opening its code. I did not rebuild the six book series, the January weights or the plan table: they come from round 22, which has its own review, and both arms use the same ones.

| | Lab | Rebuilt |
|---|---|---|
| Steady, tested with the rule: a year / Sharpe / worst fall | 44.9% / 4.21 / 7.4% | 45.1% / 4.21 / 7.7% |
| Steady without the rule | 44.1% a year | 44.3% a year |
| Steady at double costs, without and with | 35.5 to 36.3% | 35.8 to 36.6% |
| Aggressive, tested without and with | 60.8 to 61.2% | 60.7 to 61.2% |
| Aggressive at double costs | 49.0 to 49.4% | 49.2 to 49.6% |
| Paired gain, steady / aggressive | +0.57 / +0.27 | +0.57 / +0.27 |
| Plan gain, steady, five seeds | +1.1 (1.07 to 1.14) | +1.09 (1.04 to 1.22) |
| Plan gain, aggressive, five seeds | +0.5 (0.47 to 0.55) | +0.48 (0.42 to 0.60) |
| Bad-case fall, steady / aggressive | 25.0 to 22.7 / 34.3 to 34.0% | 24.9 to 22.9 / 34.8 to 34.5% |

By year, rebuilt with the rule: steady +18.9, +29.8, +34.2, +113.6, +41.0 (gain +0.3, +0.9, +1.0, +1.1, +0.9). Aggressive +21.1, +37.4, +48.1, +145.2, +73.0 (gain +0.1, +0.4, +0.5, +0.7, +0.6).
The levels differ because the lab averages 30 start days for the evening-out and I use calendar months. The gain is the same on five other days of the month (steady 0.82 to 0.83, aggressive 0.43 to 0.44 points of yearly return).

## What I tried to break
- **Outside share taken as constant.** My ledger puts profit and loss on the exchange only and tops up monthly. Same gain. No emergency top-up in 2022 to 2026; the exchange money never fell below 84% (steady) or 80% (aggressive) of the last top-up. In the paths there is one about every eight years.
- **Future data.** Bill rates used two days late: no change.
- **Interest counted twice.** With bills at 0% and no failing exchange the gain is -0.01, so nothing else adds return.
- **The failure guess.** With no failures: +0.8 and +0.35. At 4% a year: +1.5 and +0.7.
- **Bills at 2%:** +0.7 and +0.4. **Half the edge:** +1.0 and +0.4. **Without 2025:** paired gain +0.58 and +0.27.

## What the lab does not say
1. **Fixed transfer fees.** The lab charges 0.1% of what moves, but the monthly amounts are small: 0.3 to 0.4% of the account in the middle, and 38 of 54 go from the exchange to the broker. $25 a transfer is my assumption, not a quote.

| Plan gain a year | No fixed fee | $25, account $100,000 | $25, account $50,000 | $25, $50,000, top-up each quarter |
|---|---|---|---|---|
| Steady | +1.1 | +0.8 | +0.5 | +0.9 |
| Aggressive | +0.5 | +0.25 | 0.0 | +0.3 |

   Below about $100,000, top up each quarter and keep the 75% emergency rule.
2. **The aggressive account has less room in a crash.** With a crash 1.5 times as deep as 10 October 2025, an exchange closes positions in 25% of three-year paths, against 0.1% today, and the bad case is 44.7 against 44.2%. The same happens in 16% of paths if the ordinary crash lands 70/30 on the two exchanges. I assumed that an exchange closes at 3% of the position value. The steady account does not have this problem.

## Not checked
Taxes on the interest, real on and off ramps between a US broker and an exchange for a customer in Indonesia, each exchange's own maintenance margins, and the crash losses of the two coin books (round 22 figures).

Code: `tested.py` (real days), `paths.py` (three-year paths), `transfers.py`. Output in `data/`. Rebuilt returns: `returns_steady_rule_rebuilt.csv`, `returns_steady_now_rebuilt.csv` and the two aggressive ones.
