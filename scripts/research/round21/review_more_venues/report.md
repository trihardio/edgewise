# Review of more_venues (24 December 2026)

Both rules were rebuilt from the claim text before the lab's engine files were opened. The lab's folder was only read.

| Claim | Verdict | Lab | Rebuilt |
|---|---|---|---|
| lean_okx_listed | HOLDS | 68.8% a year, Sharpe 2.65, worst fall 11.1% | 65.3%, 2.59, 11.2% (2025 +48.0, 2026 to 21 December +82.0) |
| small_coin_carry_third_per_exchange | HOLDS, but the cap costs return | 16.0%, 4.48, 6.0% | 15.5%, 4.33, 5.5% |

## lean_okx_listed
- **Gap to the lab:** the two sets it switches between are almost tied. The lab picks GX, G, GX, G; I get G, G, GX, G. With the lab's picks my engine gives +66.0, Sharpe 2.57. I also charge drifted weights, about 1.5 points a year. Daily correlation with the lab's file 0.992.
- **Future data:** none found. A fill at 00, 08, 12 or 20 UTC gives +64 to +67, one day late +64.6, two days +56.1. The OKX stamp claim is right: until 12 August 2026 a change in the ratio goes with the return of the day before its stamp (-0.26 to -0.51), from 13 August with the day itself (-0.31 to -0.36). The lab leaves 8 to 12 August a day stale, which does not flatter.
- **Costs:** 2x +56.1 (lab +60.8), 4x +39.2. Best ten days: 37 of 114 points.
- **Luck:** same weights on other coins of the month's filtered list, 0 of 300 as good (this exact chain, which the lab had not run). Gate on 40 random lists of the same size: 0 as good (median Sharpe 1.68, best 2.17, OKX's list 2.64). The filter was still found after seeing 2025 and 2026.
- **Weak spot:** a few pumped coins. Without LAB, PIPPIN and BEAT +26.7% a year, without the best 10 +9.4%, without the best 20 -4.8%. Without the best and the worst 10 +22.8%, Sharpe 1.53. Shorts made 95 of the 114 points.
- **Time:** from January to September 2025 weekly t 1.5; from October 2025 t 3.4.
- **Not better than the paper book:** at equal risk its lead over Big Money Lean's average has weekly t 0.5. Correlation 0.63 daily, 0.62 weekly. Half of each: +69.7%, Sharpe 2.65, worst fall 13.0%, so there is little to gain from running both.
- All nine sets in one account, no choice made: +59.2%, Sharpe 2.51, worst fall 14.0%.
- January 2027 choice confirmed: Gate on OKX's coins (Sharpe 2.64 since April 2024, next GX 2.51).

## small_coin_carry_third_per_exchange
- By year: 2021 +47.0, 2022 +2.3, 2023 +10.0, 2024 +22.1, 2025 +8.4, 2026 +8.2 (December -5.2). Without 2021 10.1. My engine without caps equals the round 20 reviewer's to the last digit.
- **The cap is insurance with a price.** The lab has it 0.5 points a year ahead of the uncapped book; I have it 0.4 behind (15.5 against 15.95, weekly t -0.5). Over the 72 settings the median is 14.6 against 15.1, and the cap earns more in 9 of 72.
- **What it buys:** money at Gate in 2025-26 averages 21% of the account and peaks at 38%, instead of 38% and 75%. With the claimed 2027 setting the Gate average is 27%.
- **Recent pay is thin:** 2025-26 +8.4% a year, Sharpe 1.17; at 2x costs +4.4, about what T-bills paid. All years at 2x costs 12.7. A day late 16.0.
- Other caps at the 2027 setting: 20% 14.7, 25% 15.3, 33% 15.6, 40% 15.8, 50% 16.4. A cap on Binance too: 10.7. The lab chose "Binance free" after seeing that.
- The cap does nothing against one broken hedge (EVAA, December 2026). Leaving when the perp is 5% over spot gives 16.3% and a worst fall of 2.2%, but that rule was thought of after EVAA.
- Differences by year against the lab come from the January picks (daily correlation 0.905, weekly 0.967).

## Not checked
- The lean rebuild uses the round 20 reviewer's price and Gate panel, which the lab uses too. I compared it with fresh Binance bars and funding (from July 2025) and with fresh Gate values (102 recent days) for LAB, PIPPIN, BEAT, RIVER, ZEC, TIA and BTC: no difference. The other coins were not compared.
- Whether Gate or OKX corrected older values, real fills in pumped coins, the lab's choice in other months, the carry prices against raw exchange data (round 20 sampled them), and the lab's odds of an exchange failing.

## Files
`v1_lean.py` (lean), `v2_clock.py`, `v3_attack.py`, `v4_raw.py`, `v7_filter.py`, `v5_carry.py` (carry with caps), `v6_expo.py`; outputs in `data/v*.txt`.
Returns: `returns_lean_okx_listed_rebuilt.csv`, `returns_carry_third_per_exchange_rebuilt.csv`.
