# Review of the flowbook lab, round 19 (2026-12-22)

**Both claims hold.** I rebuilt them from the claim text and the raw hourly archive with my own code before opening the lab's.
The honest number to expect is lower than the headline: about 25 to 30% a year at 1x, Sharpe about 1.5, drawdown 13 to 17%.

| 2022 to Nov 2026, 1x, after costs and funding | Lab | My rebuild | 2x costs | Without 2025 |
|---|---|---|---|---|
| v2 rolling | 33.1%, Sharpe 1.95, DD 10.5% | 34.3%, 2.11, 10.3% | 27.9% | 27.9% |
| v2 rolling, no trend and no risk layer | not given | 29.3%, 1.64, 13.3% | 23.4% | 22.1% |
| v2 fixed average (hindsight) | 43.0%, 2.50, 9.8% | 43.5%, 2.56, 10.1% | 37.7% | 39.3% |
| Machine | 31.8%, 1.87, 14.7% | 33.0%, 2.01, 11.4% | 26.4% | 29.3% |
| Machine, no trend and no risk layer | 29.4%, 1.57, 15.2% | 29.5%, 1.51, 16.7% | 22.9% | 20.0% |

My yearly returns: v2 rolling +9, +27, +40, +62, +36. Machine +9, +45, +44, +49, +21 (2022 to 2026).

## Why my numbers differ from the lab's
- **v2 fixed:** daily correlation 0.991. The rest is how a missing fact is filled.
- **v2 rolling, 2025 (+37 against +62):** the risk layer. Trend alone and trend plus volatility target had the same past Sharpe
  (2.73 each in my run), so a coin toss decides. The lab judged the layer on the old live book, I judged it on the chosen cells.
  With the lab's layer years my chain makes 31.0%, Sharpe 1.96.
- **v2 rolling, 2026 (+52 against +36):** 7 of the 10 picked cells are the same, the other 3 make the gap. Before the layer the ten
  picks made 48% in the lab's run and 33% in mine; ten random cells made 22 to 40% (5th to 95th percentile). The +52 is a lucky draw.
- **Machine:** the claim does not list its 68 facts, so I wrote 65 of my own from the same families. The result is the same, which
  is good evidence that it does not hang on the exact list. The lab's weights in my simulator give 31.9%, 1.88, 14.7%.

## What I tried to break
| Check | Result |
|---|---|
| Future data | None found. My own causal build gives the same returns. Filling one hour late: 34.5%. One day late: 32.0% (v2 rolling) |
| Dead coins | In: 682 Binance coins, 165 of them dead, sold at the last traded price. 126 coins lack positioning data and count as neutral |
| Costs and funding | Charged correctly, drift trades included. At 3x costs v2 rolling still makes 21.9%, with 2022 at -1.4% |
| Market exposure | Beta to the top 80 coins -0.04, to Bitcoin 0.01. Alpha 29.5% a year, t 4.6 |
| Leverage hidden in 1x | No. Mean gross 1.0x, highest 1.4x (v2 rolling), 2.1x (v2 fixed) |
| Luck | 40 random books: mean -5.8% a year, best +1.0%. All 126 cells made money (Sharpe 1.15 to 2.02) |
| Few days | Without the ten best days: 26.3%, Sharpe 1.76 |
| Few coins | Without the ten best coins: 14.5%, 0.89. Without the ten best and the ten worst: 24.5%, 1.39 |
| Funding | 11 points of the 34. Without it: 23.0%, Sharpe 1.50 |

## What to keep in mind
1. **The yearly cell chooser adds nothing.** Ten random cells a year average 32.0% before trend; the chooser made 29.3%. Run the
   average of all cells and drop the chooser.
2. **The menu was written after seeing the years.** With the live book's two facts only, the chain makes 25.8% (1.43). The unchanged
   round 17 book makes 21.7% (1.30). So the new facts add about 4 to 8 points a year, and that part is not proven on unseen data.
3. **Trend earned little by itself after its design years:** +14, -1 and +1% in 2024 to 2026. It helps by offsetting flow losses,
   mostly in 2023 and 2024, and 2023 is a year it was designed on.
4. **December 1 to 21 lost money in both runs:** lab -0.99%, mine -1.84%. For the rolling 2026 picks with trend: -1.43%.
5. **Leverage:** v2 rolling at 2x made 76% with a 21% drawdown, at 3x 127% and 31%. If half the edge is gone, the chance of a 50%
   drawdown in three years is 2% at 2x and 21% at 3x; without trend and the layer, 10% and 49%. On 2025-10-10, with every coin at
   its worst price at once, the 1x book is down 27%, so 3x is already close to liquidation. 2x is the ceiling.
6. November 2026 runs without open interest and long/short data in both builds, because the archive cache stops on 31 October.

## Not checked
Market impact and forced deleveraging, the lab's resting-order results, and real fills. The December bars and positioning are the
lab's own download; four coins' bars matched the exchange exactly, the positioning files were not re-downloaded.

Code: `build.py` (panel), `rv.py` (rules and simulator), `v2.py`, `roll.py`, `machine.py`, `stress.py`, `hind.py`, `lever.py`, `final.py`,
`compare.py` (against the lab). Run `v2.py`, `roll.py` and `machine.py` first; they write the cell weights the others read.
Daily returns: `rebuilt_*.csv`.
