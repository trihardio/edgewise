# Review of lab coin_books_2 (24 December 2026, attempt 4; the earlier attempts left no folder)
All three claims rebuild. They are one bet in three versions, not three bets, and ten coins made two thirds to three quarters of it.

| Claim | Lab: % a year / Sharpe / worst fall | Mine, written before the lab's code was opened | Same rule on the lab's own coins | Verdict |
|---|---|---|---|---|
| Lean All Exchanges | 41.9 / 2.19 / 11.1 | 41.8 / 2.27 / 11.4 | 42.1 / 2.20 / 11.5, daily correlation 0.999 | HOLDS |
| Both live lean accounts in one | 61.5 / 2.67 / 11.4 | 59.0 / 2.65 / 13.0 | 58.9 / 2.57 / 12.3, correlation 0.995 | HOLDS, moonshot |
| Crowd Fade | 41.9 / 1.89 / 17.2 | 41.4 / 1.77 / 16.7 (I had to guess five of the ten sets and how the price move is taken out) | the lab's weights in my account 41.9 / 1.89 / 17.1; my own choice with its ten sets 49.8 / 1.95 / 17.3 | HOLDS, moonshot |

By year, mine: Lean All Exchanges +1, +40, +69. Both accounts +10, +57, +83. Crowd Fade (from 2023) +30, +5, +44, +101. Lean and Both start in July 2024; 2026 runs to 22 December.

## One fault, repaired
**The lab's lean panel lacks 21 coins that were in the top 100** (H, Q, O, F, C, JUP, M, W, S, SYRUP, four with Chinese names and others): 2 to 3% of member days. It comes from the round 20
reviewer's panel, whose hourly files miss them; the 4-hour table has them, and so does the live book. My figures include them. The result hardly moves, but single days do: with these coins in, LIGHT drops out of
the top 100 in December 2025, and the lab's loss of 6.7 points on 31 December (short 2.1%, the coin rose 305% in a day) is gone. That is luck of rank 100, not skill. Expect such a day.
Crowd Fade's panel has the coins.

## What I tried to break
- **Clocks:** right for Binance, Gate, OKX (its change on 13 August 2026 included) and Bybit. Each ratio moves against the price of its own day and not of the next one. My values equal the live store's since August (OKX since 16 September).
- **Delay:** a day late 43.2, 61.2 and 47.3 a year. Trading at 08:00 or 12:00 UTC gives the same or more. No use of future data found.
- **Costs:** at 2x 39.0, 54.1 and 41.9 (Crowd Fade with the lab's sets; my blind version 33.5). At 3x 36.1 and 49.2.
- **Prices:** the largest coin-days are real. EVAA +543%, JELLYJELLY +195% and LAB +93% stand on Binance's own API, with 54 to 763 million dollars traded in each of the four-hour bars I looked at. No gain from stale prices.
- **"A file that exists is a signal":** no. Coins with a value earned the same as coins without (t between -0.2 and 0.6 for all four exchanges).
- **Market exposure:** none. Lean All Exchanges: beta to bitcoin -0.04, 42 points a year left over, t 4.1. Crowd Fade beside bitcoin, the average coin and four momentum books: 36 points, t 3.8.
- **Luck:** the same weights on other coins, without costs, reach Sharpe 1.55 at best (100 draws) against 2.96, and 1.09 (60 draws) against 2.17 for Crowd Fade.
- **Leverage:** none. Long plus short is 0.75, 0.90 and 0.95 of the account.

## What is weak
- **A few coins.** Without the 3 best: 25.3, 31.4 and 30.6 a year. Without the 10 best: 9.5, 15.0 and 13.4. LAB, PIPPIN, BEAT and MYX are among the ten best in all three.
- **The gain over the live lean is not proven for Lean All Exchanges:** +13.5 points a year at equal risk, t 1.7 (lab +19, t 1.9). For Both accounts +22.8, t 2.7 (lab t 3.2). What is clearly better is the fall: 11 to 13% against 18.7%.
- **The mix was chosen with 2024-26 in view.** With a fixed band of 0.1%, 13 ways to combine the exchanges give Sharpe 1.61 to 3.00; their average is 2.67 (55.8% a year), Lean All Exchanges 2.62, Both accounts 2.86.
  Choosing the mix each half year from the past gives 60.7% and 2.43. So the family holds, and which member is best is not known.
- **The do-not-hold list adds nothing sure here.** Without it 40.6, 57.5 and (lab's sets) 46.3. With the list the live module really used each January, instead of the lab's fixed one, 40.1 and 55.4.
- **The rolling choice of the band costs more than it helps:** 41.8 against 51.2 with 0.1% fixed. The lab's rolling number is the honest one, because 0.1% was seen to be good afterwards.
- **Quiet years are small.** Binance's lean alone, January 2023 to June 2024 (before the lab's window): 15.8% a year, Sharpe 1.08, of which 2024 only +1. All 720 crowd versions made +4 in 2022 and +2 in 2024.
- Q4 2026: Lean +0.1%, Both accounts -2.7%, Crowd Fade +11.8% (lab's sets).

## Plan on
15 to 25% a year for Lean All Exchanges and Crowd Fade, 20 to 35% for Both accounts, with falls of 15 to 20%. This is my judgement from the years without 2026 (25, 44, 26) and the results without the best coins, not a test.
Lean All Exchanges and Both accounts correlate 0.86 with round 20's Big Money Lean, Crowd Fade 0.71. **Do not add them up beside the live lean: replace it, or run one of them in its place.**

## Wiring
- The live job must read all 100 coins, short and Chinese names included.
- Gate's newest daily row can still show its first minute (known in `big_money_lean.py`). Bybit's stamp is the end of its day.

## Not checked
- Whether an exchange rewrote old ratios after first publishing them. My files and the live store agree, but both were filled in December 2026.
- Fills inside a pump beyond the 1% memecoin cost, liquidation of a short that triples within a day, and the lab's sizing at 2x and 3x.
- Bybit's live endpoint, Crowd Fade after 1 November 2026 with Bybit data, and the lab's "2.19 to 2.31" for holding both.
- The unlock dates were taken from round 21's flag file, not rebuilt.

Own code: `p1_panel.py` (raw files to a panel), `lib.py` (rule and account), `e1_lean.py`, `e2_crowd.py` (both before reading the lab), `e3` to `e8` (attacks). Logs in `data/`. Daily returns: `returns_lean_all_exchanges_all_coins.csv`,
`returns_lean_two_accounts_in_one_all_coins.csv`, `returns_crowd_fade_rebuilt.csv` (blind), `returns_crowd_fade_labsets.csv`.
