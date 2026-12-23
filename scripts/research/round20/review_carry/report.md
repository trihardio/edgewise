# Review of the carry lab, round 20 (2026-12-23)

Both rules were rebuilt from the claim text with new code (`cc.py`, `rv.py`) before the lab's engine was opened. The lab's folder was only read.

| Claim | Lab | Rebuilt | Verdict |
|---|---|---|---|
| small_coin_carry | 18.2% a year, Sharpe 5.7, worst fall 2.1% | **16.0% a year, Sharpe 3.6, worst fall 5.6%** (2021 to 20 Dec 2026) | WEAKER |
| reverse_carry | 45.1% a year, Sharpe 4.7, worst fall 1.4% | the sum can be repeated, the loans cannot: **8.6% a year, Sharpe 1.4, 11 trades** on the only stretch where the loan pool can be seen (14 April to 21 December 2026) | BROKEN |

## 1. small_coin_carry: real, but smaller and bumpier

By year, %: 2021 47.4, 2022 1.7, 2023 10.2, 2024 21.1, 2025 10.9, 2026 9.0 (December 2026 -4.85). Without 2021: 10.5 a year, 6.1 over T-bills. 2025-26: 10.1 a year.

What was wrong, in order of size:
1. **More money at work than the account had.** A pair is trimmed only after its capital has grown 35%, and nothing stops the total from passing 100%. In the lab's run it did on 57% of
   the days in 2021 (up to 139%), 67% in 2022, 36% in 2024 and 25% in 2025-26. No loan is charged, and the margin top-up it assumes has no cash behind it. Capping the total at 100% in the lab's own
   engine, nothing else changed, gives 15.4% a year. With the picks redone it gives 16.1%. My engine gives 16.0%.
2. **The 2.1% worst fall was a small slot, not a safe rule.** EVAA (December 2026) lost about half its coin value in the lab's log while its slot happened to be 40% of normal size (2.9% of the
   account instead of 7.5%). With a normal slot that pair costs about 4 to 5% of the account. December 2026 over the lab's 96 settings, capped: worst -5.9, median -2.4, best -0.7. With the
   picks redone: -5.0, and a worst fall of 5.9%. The lab's -1.61 is better than the middle of its own grid (my 72 settings: median -3.6).
3. **Seven held pairs vanish on 30 November 2026.** The lab fetched December only for coins that were still liquid, so held coins that were not (XNY, NAORIS, B, ZEST, BSB, LAB and
   MUBARAK) were closed for lack of a bar. I fetched 25 missing series. Effect on the return: almost none (+0.02 a year).
4. **The engine looks one day ahead when a leg stops trading** (`live` needs tomorrow's open), and leaves at the last good open. Delistings are announced, and LINA's perp stopped at 09:00 UTC on
   27 March 2025, before most of the spot fall (0.00065 then, 0.00033 at midnight), so this does not flatter much: closing at the last prices instead gives 16.4%, an extra 10% loss on every dead leg 15.3%.

What held up: the 24 trades I checked against Binance, Gate and Bybit match the panels on every price, and on funding for all but RATS, whose stamps Binance no longer serves. One day late: 15.9%. Price gap under 1%:
16.0%. Spot volume over $2m: 14.9%. All 72 settings (ridge left out) earn 13 to 17% a year.

What stays weak (capped, mine): 2x costs 13.4% a year, but 6.5% in 2025-26 and only 2.9% in the lab's capped engine, under T-bills. Binance spot alone 2.5 and 2.2 in 2025 and 2026, under T-bills. Without
Gate 5.1 a year in 2025-26. So the recent pay is for holding coins on Gate and Bybit, as the lab says. "Leave when the perp is 5% over the spot" gives 17.2% and a 2.1% worst fall, but it was
thought of after EVAA, so it is worth adding on paper and not worth counting.

## 2. reverse_carry: the profit sits where there was nothing to borrow

With the lab's data and picks my engine gives 46.7 to 51.6% a year (depending on how "the last rate" is read), so the arithmetic is right. Two inputs are not.
1. **OKX does show how full the pool is.** The same endpoint returns two fields. `rate` is what borrowers pay: times one day it equals the `rate` of `interest-rate-loan-quota` on all 9 coins
   compared. `lendingRate` is what lenders get. Since about 14 April 2026 lendingRate / rate is the share of the pool lent out, and the borrow rate follows it (12% at a fifth lent, 28% at half, 52%
   at 95%, then a jump to 200 to 314% when all of it is lent). The lab saved only `lendingRate`, and its "ceiling" test looks for exactly 100, 200 or 365%, so it reads 201 to 314% as open.
2. **Of the lab's 17 trades since 14 April, 11 were opened with the pool 100% lent.** They made 5.7 of the 6.7 points earned (KAITO, 9 August, +21%, rate 238%). When the edge was above 1% a day the pool was
   at least 97% lent on 96% of the days. The better the trade looks, the less there is to borrow.
3. **With "pool under 97% lent" as a rule,** the lab's 2026 pick made 5.8% from 14 April to 21 December against 2.7% for T-bills: 11 trades, 4 won, and one (ENJ, +9.4%) made about half of it.
   All 144 settings: median 6.6% a year, from -5.6 to 10.5.
4. **Before April the pool cannot be seen,** so 2025 and the first quarter of 2026 (where nearly all the profit is) are not proven either way. One hint: 81% of that profit came from trades opened while the
   loan rate was climbing, which is when borrowers outnumber lenders.

Smaller points: the lab's borrow cost (lendingRate / 0.85) is 2 to 6 times too low when the pool is mostly idle and 18% too high when it is full; the two errors cancel (+0 to 1 point a year). The "at least 5 days of
14-day funding" coin list is hindsight, and rates were sampled only around such spells, but the 26 coins and the days it left out would have added profit, not removed it. One day late drops 2025 from 83.0 to 8.0% in my widest version.

## Use on paper
- small_coin_carry: yes, with the total capped at 100%, a full slot assumed for the bad case, and the 5% gap exit logged beside it. Expect about 10% a year, and a 5% fall from one broken hedge.
- reverse_carry: only as a watch list. Gate every entry on lendingRate / rate below 0.97, and log the ratio each hour. It is free and answers the lab's open question.

## Not checked
- Whether OKX grants a loan when the pool is, say, 90% lent, and whether it recalls loans. Loan limits are today's.
- OKX's own prices: the rebuild uses the same Binance and Bybit stand-ins. The lab's hourly OKX replay was not repeated.
- The ridge signal and random pairs were not rebuilt. Order book depth before December 2026 is unknown for both claims.
- OKX's written definition of the two rate fields was not found; the reading rests on the numbers above.

## Files
`cc.py`, `c9.py` (main book and stresses), `c10.py` (the lab's engine with repairs), `c11.py` (raw data check), `dl1.py`, `patch.py` (December bars), `rv.py`, `r2.py` to `r6.py` (reverse book, loan pool).
`returns_small_coin_carry_corrected.csv` (2021 to 20 December 2026), `returns_reverse_carry_corrected.csv` (14 April to 20 December 2026 only). Run from the repo root through `scripts/heavy.py`.
