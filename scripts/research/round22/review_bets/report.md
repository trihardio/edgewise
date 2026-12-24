# Review of lab "bets": TruEV Early Bird (25 December 2026, 00:30 local)

**Verdict: HOLDS at the quoted prices. The size is not proven.** My rebuild earns more than the lab claims. The dollars rest on 25 contracts standing at every quote, and nobody recorded that before 24 December.
The size that other takers really took supports about a third of the money: $377 on $1,000 in seven months, not $1,104.

## Rebuild, before the lab's code was opened
Own Kalshi download (2,310 markets, 153 settled index days, 15 April to 23 December) and own Yahoo hourly bars (HG=F, PA=F, PL=F).

| $1,000 account, 25 contracts, no compounding | Total | Simple yearly pace | Sharpe | Worst fall, of the starting money | Months up |
|---|---|---|---|---|---|
| Lab, rolling choice, June to 23 December | +110.4% | 188% | 6.1 | 8.2% | 6 of 7 |
| **Mine, same words, own code** | **+135.6%** | **231%** | **6.3** | **10.0%** | **6 of 7** |
| Mine, order 5 minutes later, at most 2c above the signal price | +115.7% | 197% | 5.5 | 9.9% | 6 of 7 |
| Mine, 30 minutes later, same limit | +73.6% | 125% | 4.2 | 10.0% | 6 of 7 |
| Mine, one hour later, any price | +75.0% | 128% | 3.9 | 10.0% | 6 of 7 |
| Mine, every bet 3c dearer | +116.2% | 198% | 5.5 | 10.7% | 6 of 7 |
| Mine, fee twice | +124.0% | 211% | 5.9 | 10.3% | 6 of 7 |
| **Mine, only the contracts others took at our price within 2 hours** | **+37.7%** | **64%** | **5.0** | **3.4%** | 7 of 7 |

Mine by month: Jun +15.2, Jul +17.1, Aug +21.8, Sep +39.2, Oct -2.7, Nov +23.7, Dec +21.3. 477 bets on 108 days, 60.0% right at 47.6c, +11.4c a bet, day t 5.4.
Frozen rule: 802 bets, 136 days, 67.6% right, +11.8c a bet, day t 7.9; one hour later +7.2c, t 4.7; 3c dearer on the same bets +8.8c, t 5.9. Lab: 802 bets, +11.4c, t 6.8.

## Why mine and the lab's differ
- Frozen rule: 771 of 802 bets are on the same strikes, 734 of those on the same side. Dollars $2,366 against $2,286. The cause is the weights: the lab's words leave the scale of the ridge and the kind of "miss" open.
- Rolling choice: +136 against +110 because the picks differ. My chain stayed with copper alone; the lab's took the blend in September and November. Daily correlation 0.82.
- All six settings earned between +133% and +184% from June, so the choice of setting is not where the result comes from. Their average is +158%.

## Attacks that failed
- **Future data in copper:** the lab stamps Yahoo's bars at the end of the hour (equal to my bars in 100% of hours). Yahoo and Binance copper agree without a shift (0.96; one hour either way about -0.07).
- **Yesterday's value used too early:** both versions wait for 15:00 UTC or Kalshi's settling time, whichever is later.
- **Wrong answers:** 2,294 of 2,295 results agree with value against strike; the other is a tie after rounding (10 June).
- **Stale quotes:** the first price of a candle always equals the last one carried forward. Bets on a quote from that same hour earn +12.3c.
- **Luck:** copper paths of other days, 200 draws: average -2.4c, best +1.1c, real +11.8c. No copper at all: 0.0c.
- **A few days:** the best 10 of 136 days bring 35% of the money. Without values older than two days: +11.4c.
- **Order of writing:** file times fit the lab's story. The April to July quotes landed at 22:48, after the rule file of 22:30.

## What is weak
1. **Size.** Somebody took our side at our price within two hours in 32% of the rolling bets, 2,254 of 11,925 contracts. Those earned +16.6c a contract, so the fills are not the bad ones.
   On 24 December (13 to 16 UTC) 90% of the best prices between 5c and 95c showed 25 contracts or more. Half of the bets (393 of 802) fall at 02:00 and 03:00 UTC, when the first real quotes appear (the hour before, the spread is 98c). In the middle case nobody had traded in that hour, and no book of those hours exists.
2. **Speed.** After 5 minutes 87% of the prices are still there, after 30 minutes 68%. The bets that ran away were the better ones (+21c), so the order must go out by itself.
3. **The market shrinks:** Kalshi's volume fell from 788,000 contracts in May to 80,000 in November and 25,000 in December so far.
4. **One year, eight months, no market from 13 June to 22 July.** The pace of 188% is arithmetic, not a yearly return. October lost in both versions.
5. The menu (edges, blend, hours 1 to 23) was drawn up after September to December had been seen. April to August was unseen and carries the proof.

## For the paper account
Log the book at the signal, above all from 01:00 to 04:00 UTC, and count only the contracts that stood there. Expect $2.50 a day (size others took) to $8 a day (25 contracts, 5 minutes late) on $1,000. Stop if the first 100 bets earn less than 3c each.

## Not checked
Order-book sizes before 24 December, the hour at which Truflation shows its number, the answer of 24 December, and whether Indonesia allows an account. The trade tape is the lab's download; it matches Kalshi's volume field in every month except December (85%, the last days are missing).
My first Yahoo request used a browser name as User-Agent, against the brief. I deleted those files and fetched them again as `paper-research-reader`.

## Files
`fetch.py`, `rebuild.py`, `book.py`, `run1.py` (main numbers), `attack.py`, `run2.py`, `fetch_min.py`, `run3.py` (minutes and size), `cu.py`, `tape.py`, `hours.py`; outputs in the `.txt` files of the same names.
Returns: `returns_truev_rolling_5min_review.csv` (25 contracts, 5 minutes late), `returns_truev_rolling_taken_review.csv` (size others took; use this one for sizing), and the same two for the frozen rule.
