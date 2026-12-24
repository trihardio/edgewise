# Review of picks_coins: Coin Pick Book

**Verdict: HOLDS.** My own rebuild from the text and the raw bars earns 39.5% a year (Sharpe 1.63, worst fall 18.1%) against the claimed 35.4% (1.50, 22.4%). Daily correlation 0.978. No use of future data found.
Keep the lab's lower figure. The folder of the earlier attempts did not exist when this one began, so everything here is new.

| | 2022 | 2023 | 2024 | 2025 | 2026 to 20 Dec | a year | Sharpe | fall |
|---|---|---|---|---|---|---|---|---|
| Claim | 4.7 | 23.1 | 43.3 | 64.1 | 48.8 | 35.4 | 1.50 | 22.4 |
| My rebuild | 13.0 | 23.1 | 44.2 | 64.5 | 58.5 | 39.5 | 1.63 | 18.1 |
| My rebuild, 2x costs | 1.9 | 10.3 | 24.2 | 36.2 | 37.4 | 21.3 | 0.99 | 24.0 |
| My rebuild, every trade pays both costs | 6.6 | 13.5 | 27.5 | 45.7 | 43.0 | 26.5 | 1.18 | 22.1 |
| the same at 2x costs | -9.4 | -6.2 | -3.0 | 6.7 | 11.8 | -0.3 | 0.09 | 41.1 |

## One thing the rule text leaves out
The lab's account nets a coin's time exit against a new entry of the same coin at the same 04:00, and so do the first and third rows of mine. That is a fair way to trade, but it is worth 13 points a year. **Whoever wires this must trade the difference in units, not close and reopen.**
A version that pays both costs on every trade is a 26% book and earns nothing at double costs.

## Why the two figures differ
- The lab's score of one version (families, t over 1, plus 14 days) in my account: 31.6% against its 32.4%, daily correlation 0.998. So fills, stops, funding, costs and slice agree.
- The rest is how the facts are written: I used open interest in coins, not dollars, for its change, and other small choices. In that one version 6.7 of the 10 picks a side are the same, and it earns 43.7% with my facts. The 16 averaged agree much better than any one of them.
- `returns_coin_pick_book.csv` equals the mean of the lab's 16 stored versions, 1,815 days.

## Attacks (netted unless said)
| Attack | Result |
|---|---|
| Acts a day late, three days late | 38.9%, 34.3% |
| Filled at 01, 08, 12, 16 or 20 UTC | 39.1 to 40.9% |
| 27 trade shapes (5, 10, 20 a side; stop none, 1 in 20, 1 in 50; target none, 1 in 10, 1 in 20) | average 37.3%, Sharpe 1.59; all 27 positive |
| Shape chosen each January on earlier years only | 48.6%, Sharpe 1.71, fall 25.5 |
| 40 coins a side (not netted, against 26.5) | 2.9%: only the ends of the list pay |
| Without its 10 best coins; without the 10 best and 10 worst | 25.8%; 33.4% |
| Coins over $10M a day only | 33.8% |
| No memecoins; memecoins at 28 bps slippage instead of 1% | 43.2%; 44.8% |
| Stops filled 1% or 3% worse (not netted, against 26.5) | 25.4%, 23.2% |
| No do-not-hold list (not netted, against 26.5) | 24.2% |
| 1.5x and 3x costs | 30.1%, 5.5% |
| 30 twins (coins wear another coin's score, four versions, real 40.1%) | mean -10.2%, best -2.3% |
| Coins that stopped trading during the trade | 196 coin-days, no profit from them |
| 2021, facts chosen on half a year of data (not claimed) | +21.5%, Sharpe 0.84 |
| Market exposure (not netted) | beta 0.09 to bitcoin, -0.18 to the average coin; 23.0 points a year left over |
| Without 2025 | 33.8% |

Green days 53%, weeks 60%, months 75%. Worst day -5.3%, week -9.5%, month -12.5%. The t of the daily mean is 3.6 over 260 weeks.

## What stays weak
- **The money is the flow facts.** Take taker share and buying over open interest off the menu and it makes 10.9% (Sharpe 0.63). Take off everything Flow Book v2 uses and it makes 11.8% with a 36% fall.
  Earlier rounds had found those facts on the same years, so the menu is not blind, only the yearly choice from it. The funding and taker facts did already pass on data before 2022 (t -4.2 and +2.4 on 1 January 2022), which helps.
- **Shorts make the profit, and neither side stands alone:** shorts alone -29% in 2023, longs alone -44% in 2022.
- **Wild shorts:** the 1-in-50 stop can sit more than 100% away. BULLAUSDT in March 2026 cost 2.5 times its position. The worst coin cost 3.4% of the account in two weeks at 1x. At 3x that is 10%. The lab's own 60% cap on short stops is worth using.
- 10 of 260 weeks give 73 of the 177 points.
- Plan on the lab's 20 to 35% a year.

## Sameness
`same.py` on the claim: different. Highest 0.64 weekly (round 21 shared coin account), 0.63 with Flow Book v2 plus the do-not-hold list.

## Data
682 Binance coins, 165 of them stopped before December 2026; hourly bars from January 2020 to 21 December 2026 (December: the 420 most traded); three old coins have no funding file. The list of known top 100 agrees with last month's volume (96 to 99 of 100 in three months I checked).
The live positioning feed agrees with the archive: 0.02% for long/short, 0.09% for open interest.

## Not checked
- The lab's grade table, its replay of the screener's picks, the pattern test, `coin_rank.py` and today's list.
- The borrow and unlock flags: I used the table made by round 21's reviewer, not the raw pages. The list adds about 2 points.
- Real order-book depth in the small coins. A traded coin has a median daily volume of $35M, one in 20 under $5.5M.
- A live module that makes the yearly choice does not exist yet.

Code: `prep.py`, `facts.py`, `fwd.py`, `pick.py`, `base.py` (rebuild); `attack.py`, `shape.py`, `last.py`, `gap.py` (attacks). Logs in `data/`. My daily returns: `returns_coin_pick_book_rebuilt.csv`.
The start day of the account was corrected and the netting option added before the first run. The lab's code was read after my rebuild was written and before it ran (it was in the queue), so the hashes in `frozen.sha` are of the version before those two edits.
