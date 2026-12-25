# Review of flow_backup (25 December 2026)

Both claims hold as numbers. Neither is a new edge: the first is a small improvement of a live book, the second a spare that adds nothing to the six books today.

| | lab | rebuilt | 2x costs | verdict |
|---|---|---|---|---|
| Lean with both crowds (July 2024 to 22 December 2026, rolling band) | 77.4% / 3.02 / fall 11.7 | **76.7% / 3.01 / 11.9** | 66.1% | HOLDS (moonshot) |
| Backup Book (June 2022 to November 2026) | 48.2% / 2.60 / 10.2 | **52.8% / 2.87 / 12.2** | 40.0% | HOLDS |

How: round 22's reviewer panel (raw prices, funding, monthly members, ratios) and account; the rules written from the claim text before the lab's code was read (l1.py, l5.py). The Backup Book's combination is my own code (bb.py), on a panel widened to all coins its parts hold. Its text was enough for that, but I had seen the lab's code by then.

## 1. Lean with both crowds
By year: 2024 (from July) +10, 2025 +75, 2026 +113; without 2026 54.6%. Live form on the same days 59.0% / 2.65 / 13.0 (+10, +57, +83).
With the lab's own Bybit table my code gives its headline exactly (77.4 / 3.02 / 11.7).

- **The lab's Bybit table had a download hole.** JUP, W, T, M, S, H, 4, SYRUP, SHIB1000, 1000TURBO, 10000SATS, 1000NEIROCTO, PUMPFUN and others trade on Bybit and have a value, but were read as "no value" and left out. A live reader would see them. I downloaded them: coverage of members goes from 80-96% to 89-99% a quarter, and the result stays.
- **Gain at equal swings, one band for both forms** (mean of five bands): +3.5 points a year since July 2024 (t 2.2), +3.1 since November 2023 (t 2.4), +5.9 since July 2025 (t 2.4). Before July 2025: +0.5.
- **It is mostly not Bybit's information.** Real values +3.7 (three bands), values of other coins +2.3 in the middle, 5 of 24 shuffles as good. Binance's own ratio on Bybit's coin list alone gives +1.9. If a coin without a Bybit value stays in on Binance's rank, +0.7 (t 0.7). What earns is giving Binance's crowd ratio less weight and leaving out coins that Bybit does not list. Random coin lists of the same size give +0.2.
- Since July 2025 the gain is 6.8 points of profit; without its five best coins 0.9.
- Honest details checked: Bybit's daily value at 00:00 equals its hourly value of 00:00; a day late +3.7; coins whose Bybit history is deleted read as Binance's ratio +3.5.
- **Plan (round 22's file):** +0.5 / +0.8 with the rolling band, +0.6 / +1.0 with one band of 0.1%. The live form with that one band already gives +0.5 / +0.5. So the band is worth about as much as the change.
- **For wiring:** Bybit uses other names (SHIB1000USDT, 1000TURBOUSDT, 10000SATSUSDT, 1000NEIROCTOUSDT, PUMPFUNUSDT, 1000000BABYDOGEUSDT, RAYDIUMUSDT). A coin without a value leaves the lean and the sum, and stays in the size fact.

## 2. Backup Book
By year: 2022 (from June) +9, 2023 +35, 2024 +37, 2025 +86, 2026 +80. Without 2025 44.5%, at 2x costs 32.9%. To 22 December 2026 51.8% / 2.82. December with Winner Picker: about -0.5% (the lab's +1.6% left the Picker out).

- With the lab's own tables my combination makes 52.2% / 2.84 / 12.3, daily correlation 0.965. The gap is Winner Picker: I used round 19's reviewer's positions, and kept its coins that never made a monthly top 100 (3 to 9% of its longs, dropped by the lab).
- **A small look ahead, repaired:** Gate's files exist only for coins that were in a top 100 at some time, also later. In ranks 101-200, 4 to 6% of the positions were in coins that joined later. On coins known by the day that part makes 19.1% / 1.39 instead of 23.7% / 1.71. The book loses 0.9 points.
- Choice in other months: 47.5 to 55.3%. A day late 47.2% / 2.65. No swings target 25.7% / 2.93, fall 5.9 (this is the book at gross about 0.5).
- Without one family: 39.2% / 2.21 (no Picker) to 54.1% / 2.84 with a fall of 8.5 (no 42 facts). **Leave the 42 facts out:** they add nothing and need a job of their own. Without them and without Gate 101-200: 54.8% / 2.84 / 9.0, 2x 41.3%.
- Without its 10 best coins 32.7% / 2.01, 20 best 22.7% / 1.57. Without its 20 best days 33.8%. Biggest: EVAA 29 November 2026 +3.8 points (+540%), Q, JELLYJELLY.
- Same weights on other coins, before costs: middle -0.13, best of 20 1.08, the book 3.42. Beta to bitcoin -0.05.
- 10 October 2025 with every coin at its worst price at once: -30.5% (the real day +4.8%).
- Against Lean two at equal swings since November 2023: +7.7 a year, t 0.7. Nothing proven.
- **Plan:** in Lean's place -0.1 / -0.8. As the only coin book 13.0 / 16.2%. It earns no money for the account now.
- **What cannot be repaired:** all nine parts were known to have worked in these years. Only 1 to 22 December 2026 is fresh, and it made -0.5%. Expect half or less.
- Correlation with Crowd Fade 0.62; under 0.7 with every book of rounds 19 to 22.

## Not checked
The 42 facts and Miner All's formulas were taken as positions from the files (Miner from round 20's review), not rebuilt from raw. The lab's sections on how much Flow Book to hold and on dead Flow Books were not checked.

Files: returns_lean_both_crowds_repaired.csv, returns_backup_book_repaired.csv. Code: l1 to l6 (lean), q0, q1, c1, bb, b1 to b3 (Backup Book), pl (plan).
