# Paper against backtest, second time (25 December 2026)

Ledgers of 07:23 and 08:24 local. Nothing outside this folder was changed. No strategy is claimed: this lab hands over checks, rules and faults.

**Short answer.** The accounts do what their rules say. The coin accounts together are down $11,150 (Kick-off Short's $5,000 account is at zero and not in it): $8,454 on price, $2,775 on trading cost, funding +$82.
Four fifths of what the flow and learned books lost on price is one shared bet. December, the only month nobody had seen, was bad for that bet: the four flow books together had a worse
stretch in only 4% of all 24-day windows. And paper is slow: one account needs a middle of 36 years to prove its plan, all 68 together about a year and a half to two.

## The accounts that lost most
| Account | So far | Cost in it | Place in its tested spread | December on the live code | Verdict |
|---|---|---|---|---|---|
| Winner Picker | -1.62% | 0.16 | worse than 95% | -8.1%, worse than 99.5% | No fault. The worst December of all; coins that died that week (LYN -98%, GUA -94%) cost about half |
| Flow Machine | -1.36% | 0.19 | worse than 90% | -4.6%, worse than 96% | No fault in the rule. 22 minutes late today cost $153 |
| Venue Fade | -1.31% | 0.05 | worse than 94% | one trade | Real cost: its DIA short paid $1,200 of funding in a day, rebuilt to $2. The late sale is repaired: today's short was filled at 00:00:05 |
| ML Book | -1.25% | 0.18 | worse than 95% | -3.1%, worse than 94% | Bad luck, the shared bet |
| Big Money Lean | -0.58% | 0.16 | worse than 78% | +3.1% | Bad luck |
| Upgrade Fade | -0.48% | 0.05 | worse than 79% | one trade | Bad luck: one short, MANTRA |

## One bet or many
- Flow Book, Flow v2, Flow Machine, ML Book, Winner Picker: $5,365 lost on price, $4,339 of it (81%) one common factor over 57 hours. It is mostly not the market: each book's beta to bitcoin is -0.1 to 0.1 and to the average coin -0.2 to 0.0, though the factor itself is linked to the average coin (0.56 over the last 24 hours). Miner All belongs to it.
- Lean's four accounts are a second bet (0.6 to 1.0 alike), slightly the other way round. Venue Fade, Upgrade Fade, Unlock and Carry stand alone.
- Five coins (DIA, ONDO, PUMP, RIVER, NEAR) are $5,900 of the $10,488 lost in coins. 14 books lost on ONDO.
- $1,540 of the $2,775 cost was opening whole books, once. 37% of all positions would cancel in one account.
- 17 of 20 books are down before opening costs: rare in number (0.4% of tested windows), ordinary in size (8% of windows were as bad).

## What was replayed
Asked again for the same moment, weights alike: Flow Book, Trend Book, Flow Machine, ML Book, Winner Picker and its list twin, Lean, Lean without risky coins, Lean OKX, Gate Crowd 1.0000; Miner All 0.9998; Lean All
0.9996; Flow v2 and its list twin 0.9995; Coin Pick Book 0.9991. The Shared Coin Account holds its books' parts to the cent. Prices lie in their 1-minute bars, but for 28 coins of four books whose time stamp is too early (fault 8, the likely cause). Every result adds up from price, funding and cost.
Over December the live code is 0.95 to 1.00 alike to the reviewers' own days (Lean OKX 0.89).
American accounts: the orders for 24 December were played here on Yahoo's bars of 07:57: Discount Snapback +0.79%, Engine A -0.05%, Engine B -0.09%, both Shields -0.05%, Crowd Clock -0.03%, Insider Scorecard -0.01%
(`data/stocks24.json`). Their ledgers had not booked that day by 10:05: the Engines because of fault 1, the fund accounts because the fund values are not out.
Not replayed again (code unchanged since round 22's check): Listing Short, Bounce Short, Unlock Short, Team & Fund Exit, Small-Coin Carry, HLP, Coin Rotation. Not checked: Watched Winners' voters, Kick-off Short's
model, Filing Drift's parsing, Taiwan and Jakarta (no session yet).

## Rules written before the results
- `pass_drop.csv`: 68 accounts, each with its measure (return less a frozen share of its index), planned return, end and keep lines on 31 March, 30 June and 31 December 2027, and the chance that a book without an
  edge passes (11%). `group_rules.csv`: the same for 13 groups. A group's result = the sum over its accounts of (result / yearly swing) x `scale_per_account`.
- If nobody has an edge 7 or 8 accounts pass anyway; if all earn their plan 16 do. On 31 March 2027 the best of 68 worthless accounts shows +28% and a Sharpe of 2.7. So a single star proves nothing.
- Rule proposed: real money needs three things, the group over its keep line, the account not under its end line, and a replay that agrees within 0.3% a month.
- Coin accounts together: keep at +12.9% on 31 March or +14.0% at the end of 2027, end at -3.8% or +8.6%. A sound group passes 76% of the time, a worthless one 11%.
- New version against old on paper takes 14 to 750 years (`pairs.csv`). Decide that from backtests.

## Faults, most pressing first
| # | Where | What | Repair |
|---|---|---|---|
| 1 | `stock_book.py:94` `_lost_days`, `us_engine.py:163` | **Urgent, before Monday 28 December 22:30.** Yahoo lost the close of 24 December for SPY, QQQ and most big names. The app rebuilds the day from hourly bars but leaves the adjusted close empty, and the Engines ask for exactly that: A and B fail every 30 minutes. Engine A is in the plan's six books | Fill an empty adjusted close with the day's close (tried in `adj_fix.py`: the targets come at once) |
| 2 | stop rules, e.g. `lean_okx.py:49`, `lean_all.py:48`, `gate_crowd.py:47`, `coin_ban.py:45`; closing in `flow_book.py:225` | 1.25 x the tested worst fall closes the account for good. A Lean OKX that earns its plan is ended in 62% of years, Lean All 42%, Gate Crowd 41%; 27 of 68 accounts over 10% (`stops.csv`) | Let it go on on paper, marked "no real money". A cleverer stop did not help |
| 3 | `screener/crypto.py:52, 193, 204`; `binance_budget.py:32` | While its table is being refreshed (an open Screener page, a scan) the Screener asks for 515 coins' open interest every 5 minutes, of 900 requests allowed (the counter stood at exactly 515 at 00:20 UTC). Flow v2 needs 450, Flow Machine 150: both 20 minutes late today, $250 with the list twin | Hold the Screener's reads from 00:00 to 00:15 and 04:00 to 04:15 UTC, or cap them at 300 |
| 4 | `books.py:90-99` `start`, `flow_book.py:42` | One thread for all books. It came by 17 seconds before Flow v2 may start and then worked four minutes on others | Wait for 00:02 before the round that begins just before it |
| 5 | `flow_v2.py:329`, `flow_machine.py:306`, `ml_crypto.py:368` | The 20% stop of four accounts is not in `status()`, so their cards show none | Add `halt_pct` |
| 6 | `ml_crypto.py:46` | ML Book's card and grade use the lab's 21.5% and Sharpe 1.93; the reviewer's are 5.9% and 0.67, his years stand beside them | Show the reviewer's |
| 7 | `stock_book.py:332` | A new Jakarta account cannot make its first orders over a holiday: Vote Book sooner and both Nine Books wait for the close of 28 December | Decide from the last real session |
| 8 | `flow_book.py` `tick`, `ml_crypto.py` | The time in the ledger is when the work began; prices are read up to 90 seconds later (15 of 247 coins outside their stamped minute) | Stamp the price read |

## What could be wrong here
The planned returns are round 22's haircuts, and the swings are those of 2022 to 2026. A calmer or wilder market moves every line. Three days of paper and 24 of December say how the accounts run, not whether they earn.
