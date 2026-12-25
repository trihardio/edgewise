# paper_gap_2 notes (round 23)

Ledgers frozen 25 December 07:23 (`data/snap_0723`) and 08:24 local (`data/snap_0824`, after the coin books' trade). Scripts: `env.py` (read-only harness), `split.py`, `luck.py`, `coins.py`,
`shared.py`, `fills.py`, `targets.py`, `pass_drop.py`, `groups.py`, `pairs.py`, `accounts.py` (account -> its reviewed return file: useful to every lab).

## Findings for the other labs (08:35 local, coin accounts, ledgers of 08:24)
1. **Loss of the coin accounts together: $11,150** (without Kick-off Short's $5,000 account, which stands at 0). Price $8,454, **trading cost $2,775**, funding +$82. $1,540 of the cost was the one-off price
   of opening whole books, so running costs were about $1,235 in three days.
2. **Five books are one bet.** Flow Book, Flow v2, Flow Machine, ML Book and Winner Picker lost $5,365 on price since 22 December, and 81% of it ($4,339) is one common factor (`shared.py`, 57 hours). Miner All
   belongs to them too. Lean (four accounts, 0.6 to 1.0 alike) leans slightly the other way (-0.2). Venue Fade, Upgrade Fade, Unlock and Carry are on their own. The factor is mostly not the market (betas -0.2 to 0.1), but it is linked to the average coin (0.56 over 24 hours).
3. **A few coins did it**: DIA -$1,471, ONDO -$1,253 (14 books lost on it), PUMP -$1,158, RIVER -$1,111, NEAR -$908. The five are $5,900 of the $10,488 lost in coins.
4. **37% of all positions cancel** when the books are added up in one account ($1,333k gross, $838k net). That is the netting prize over all accounts, for the costs and one_account labs.
5. Being down together like this is unusual in number, not in size: 17 of 20 books are down before opening costs (0.4% of tested two-day windows had that share), but their average result is only
   0.41 of a normal swing under zero (8% of windows were as bad). Watch it; not a proof of a fault.

## The five that lost most, and the one that joined them
| Account | Result 08:24 | Place in its tested spread | Verdict |
|---|---|---|---|
| Winner Picker | -1.62% (0.16 of it cost) | worse than 95% of windows of 2.3 days | bad luck at the edge of its spread |
| Flow Machine | -1.36% (0.19 cost) | worse than 90% | bad luck; 22 minutes late today cost $153 of it |
| Venue Fade | -1.31%, all of it funding | worse than 94% | real cost: DIA charged shorts up to 1.5% an hour. Rebuilt to $2 |
| ML Book | -1.25% (0.18 cost) | worse than 95% | bad luck, the shared factor |
| Big Money Lean | -0.58% (0.16 cost) | worse than 78% (24 December; trades again at 12:02) | bad luck |
| Upgrade Fade | -0.48% | worse than 79%; one short, MANTRA | bad luck |

## A fault seen live today
- **Flow Book v2, its do-not-hold twin and Flow Machine traded 20 minutes late, and the app does it to itself.** While it is refreshed (an open Screener page, a scan) the Screener table asks Binance for the open interest of 515 coins every 5 minutes
  (`src/lemma/screener/crypto.py:52`, 193, 204). Our own limit is 900 such requests in 5 minutes (`src/lemma/data/binance_budget.py:32`). Flow v2 needs 450, Flow Machine 150 more. 900 - 515 - 19 others = 366 requests
  = 122 coins: "only 122 of 150 coins answered". It only got in the way because the one thread for all books came by at 00:01:43, 17 seconds before Flow v2 may start (`flow_book.py:42`), and then spent four
  minutes on Unlock Short, the ML books and Miner All (`books.py` `start`). Cost today $390 with Gate Crowd, two days ago a gain of $159: noise, not a steady loss, but it grows with every book.
- The Venue Fade repair of round 22 works: NOT was sold at the price of 00:00:05, not six minutes later.
- **Labs: no Binance `/futures/data/` calls between 08:00 and 08:30 or 12:00 and 12:15 local.** The live books share the limit.

## Checked and right
- Accounts opened on 24 December, asked again for that moment: Lean All 0.9996 alike (the rest is its no-trade band), Gate Crowd, Lean, Lean without risky coins, Lean OKX 1.0000.
- Prices: every coin of 17 books lies in its 1-minute bar (ML Book and Miner All write the time their work began, one minute before the price).
- American orders for 24 December are still open only because each book waits 5 to 6.5 hours after 16:00 New York: about 10:00 to 11:30 local today. Played on Yahoo's bars: Discount Snapback +0.79%,
  Engine A -0.05%, Engine B -0.09%, shields -0.05%, Crowd Clock -0.03%, Insider Scorecard -0.01%.

## What paper can and cannot tell (for every lab that writes a pass rule)
- 68 accounts without any edge: 7 pass a "1 in 10" bar by luck (15 in a bad case). The best of them shows +28% on 31 March 2027 and +54% at the end of 2027, with a Sharpe of about 2.6.
- One account alone needs 4 to 40 years and more to prove its planned return (middle: 37). **All 68 together, at equal risk, need 1.6 to 1.9 years**, the coin accounts together 1.9 to 2.4.
- **New against old version, account against account, cannot be settled on paper** (`pairs.csv`): 14 to 750 years at half the tested gain. Decide it from backtests.

## Added 09:30
- **December on the live code** (`december.py`, `dec_sim.py`: the rule asked again for every day since 1 December on what was known that day). It repeats the reviewers' own December: Winner Picker 0.99 alike
  day by day, Lean All 1.00, Lean 0.95, Lean OKX 0.89. So the live code is the tested strategy over 3 weeks, not only over 3 days.
- December so far, after costs: Winner Picker -8.1% (worse than 99.5% of its tested windows of that length), ML Book -3.1% (worse than 94%), Flow Book -3.1%, Lean +3.1%, Lean All +2.7%, Lean OKX +4.2%.
- **Trap for every lab: five coins died on 14 to 17 December (HEI, MOVR, PNUT, GUA, LYN) and are gone from today's Binance list.** Without them Winner Picker's December reads -4.2% instead of -8.1%, and Lean's
  +1.0% instead of +3.1%. LYN fell 98% and GUA 94% in four days. Binance still serves their bars by name.
- 25 December weights asked again: Flow Book, Trend Book, Flow Machine, ML Book, Winner Picker 1.0000 alike, Miner All 0.9998, Flow v2 0.9995 (its band), Coin Pick Book's first slice 0.9991, its stops and targets 1.0000.
- **The stop rules are too tight for books that earn their plan, not their test** (`stops.csv`): "closed for good at 1.25 x the tested worst fall" ends Lean OKX in 62% of years in which it earns its plan, Lean
  All 42%, Gate Crowd 41%, Reopen Fade 36%, Lean 30%, Winner Picker 19%. 27 of 68 accounts are over 10%. A stop set from the swings instead of the worst fall is no better (tested on 188 series,
  `stop_rule.py`: -0.15 a year in units of the swing), so: let a stopped paper account go on trading, marked "no real money", instead of closing it.
- `pass_drop.csv` (68 accounts) and `group_rules.csv` (13 groups) are written. December in the reviewed files: 13 of 23 coin accounts and 11 of 31 stock accounts in profit.

## Added 10:10: Leveraged Engine A and B are stuck since 10:01, and the cause is one missing column
- Yahoo gives 24 December without a close for SPY, QQQ, SMH, TLT, GLD, BIL, TQQQ and most big names (it had them at 07:57). `src/lemma/forwardtest/stock_book.py:94` rebuilds such a day from hourly bars, but only
  open, high, low, close and volume: **"Adj Close" stays empty**, and `us_engine.py:163` asks for exactly that. Both Engines fail every 30 minutes until Yahoo mends the day; Engine A is one of the six books of the plan.
  If it is not mended by Monday 28 December 22:30 local, they miss a decision. Tried here only (`adj_fix.py`): filling the empty adjusted close with the day's close gives Engine A its targets at once
  (TQQQ 7.0%, SOXL 2.6%). Discount Snapback's `rev5`, `off_high` and `vol` read the same column (`us_discount.py:71`) and would turn neutral without a word on a day its funds are rebuilt.
- Discount Snapback and both Shields wait for the funds' values of 24 December, which Yahoo really does not have yet. No fault.
