# Paper against backtest: what the live accounts do differently (24 December 2026)

Ledgers as of 24 December 15:05 local. Every account was replayed with its own code on the same prices, funding and calendars. Code was read at commit
`e4df895`; line numbers are from that day.

**Short answer.** No live book has a wrong sign, a missing coin or a wrong fee. The nine daily coin books hold what their rules ask for (correlation 0.997 to 1.000), and
funding is right to about $2. The money is lost in two other places: three accounts trade one version that was picked each January although their reviewer's own table
showed that the average of all versions is much better, and Venue Fade sells six minutes late.

## The three that fell
| Account | Result | Verdict |
|---|---|---|
| Venue Fade | -2.06% | Partly a fault. One short, DIA. Sold at 0.1729 at 00:06 UTC; the test sells at the 00:00 price, 0.1845. On time it stands at -1.30%. The other $712 is real funding |
| Winner Picker | -1.36% | Bad luck. Rebuilt to $2. 0.13% was the cost of opening; the rest is worse than 79% of tested starts of the same length |
| ML Book | -0.76% | Bad luck. Rebuilt to $11. 0.14% was the cost of opening; the rest is worse than 82% of tested starts |

## Faults, by money
| # | Where | Fault and proof | Corrected number |
|---|---|---|---|
| 1 | `config/round19/venue_fade.json`, `venue_fade.py` `pick` | One version a year is traded. The round 19 review called that pick "the weak part" (`review_events/report.md:20`). It is a coin toss: moving the entry by an hour or three swings it between 6% and 14% | All 128 versions in equal parts: **17.9% a year, Sharpe 1.63, worst fall 8.9%**, against 8.9%, 0.65, 22.5% |
| 2 | `config/round20/crash_net.json`, `crash_net.py:134` | The same. The review: "The choice adds nothing" | All 384, orders one bar late as live: **27.4%, 2.64, 5.2%**, against 20.4%, 2.39, 11.5% for the live version |
| 3 | `venue_fade.py:53` (`AFTER = 180`), `venues` 274-288 | Waits 3 minutes, looks for new coins at three exchanges, sells last. The price falls 0.30% on average in those 6 minutes (349 events, t -4.5; 0.41% in 2026) | DIA: $761. A year: 32.1% becomes 29.4%. Upbit and Coinbase coins are only found on the entry day itself (`WAIT`, line 48), so look at 23:50 UTC and sell at 00:00:05 |
| 4 | `us_discount.py:38` (`MOVED = 0.10`), 158-163 | Decides once a tenth of the NAVs have moved. At 08:10 UTC on 24 December 81 of 247 were still yesterday's; 36 is normal. The first buy took AVK where the final NAVs say TYG | 21.5% a year with all NAVs, 18.7% with a fifth old, 13.8% with nine tenths old. Decide again at each look until 15 minutes before the close |
| 5 | `us_discount.py` `slip` | Charges 0.21% of spread a trade. Yahoo's quotes for its ten buys, 10:21 in New York, were 0.45% wide | The round 19 review: 26.7% a year becomes 14.2% at about this spread |
| 6 | `config/round19/unlock_short.json` | One version, the reviewer wrote "does not work well" | All 80: 16.0%, Sharpe 1.19, against 8.2%, 0.66. Not proven (t 1.5), and the version now held was one of the best |
| 7 | `coin_rotation.py`, `crypto_universe.not_a_coin` | 131 tokenised US stocks (NVDAB, SPCXB, SOXLB) count as coins, 11 of the 50 most traded | No money yet, its market check is shut. If it opened today, 29% to 34% of the account would be US stocks |
| 8 | `flow_book.py:45` (`MIN_COINS = 0.95`) | A day is traded with up to 5% of the coins unread. 23 December: 90 of 95 at first. It paid $62 in two days, the rebuild $34 | $28. The cause is likely, not proven |
| 9 | Late starts on 23 December (dead connection, not sleep) | Flow Machine 7.4 hours, ML Book 4.2, Winner Picker 4.0, Flow v2 2.3 | +$159 together: luck, it could as well have been a loss |
| 10 | `options.py:293-304` | The Friday condor's window is 55 minutes (08:05 to 09:00 UTC). On 18 December the bot looked at 12:02: a week missed for both coins | Next window: 25 December, 16:05 to 17:00 local |
| 11 | Discount Snapback, session of 22 December | Yahoo lost a day's bars, no decision was made. RVT to TYG is swapped one session late | A session late all year: 17.3% instead of 21.5% |

Opening a whole book costs 0.13% to 0.15% once, about $1,040 over the nine daily books. No test shows it.

## What I tested and dropped
- **A funding limit for Venue Fade.** The reviewer asked for one after IOTX. It makes the book worse: 3.2% a year with the limit chosen each January, against 8.9%. The coins that
  charge most are the best shorts (57 events over 2% a day: +9.6% each). 19 of 20 limits did not beat the plain live version's Sharpe.
- **Another entry hour for Venue Fade.** Twelve hours early to twelve late: no pattern.

## Two repairs worth making (same bets as the running accounts)
**Venue Fade, all versions.** Filled one minute late: 17.2% a year, Sharpe 1.57, worst fall 9.4%. 2022 +4.7, 2023 +2.8, 2024 +3.6, 2025 +41.4, 2026 +38.2. Twice the costs: 16.6%. 335
events on 270 days, 70% won. The same coins on other days: 0 of 200 runs came near (median -3.2% a year). Better than 93% of versions drawn blind each year. At equal risk it beats the
January pick by 26.7 points in 2025 and 18.8 in 2026, loses 1.2 in 2023, t 2.3. On 12 events from 1 to 24 December, after the test's data end: +1.25% of the account against
+0.45%. Weakness: twenty events make two thirds of the profit, and 2022 to 2024 paid 3% to 5% a year.

**Crash Net, all versions.** 27.4% a year, Sharpe 2.64. 2021 +90, 2022 +5, 2023 +25, 2024 +52, 2025 +8, 2026 +3.5. Twice the costs about 24%. If a price must trade 1% through the order: 18.5%.
At equal risk t 3.4 against the January pick. Twelve versions (all four depths; holds of 1, 4, 12, 24 hours; the 20, 40, 100 most traded coins) give the same: 26.9%, 2.63. Weakness: inside
the worst quarter hour of 10 October 2025 it stood 53% down, the live version 51%. Never lever it.

## Checked and right
Carry, Bounce Short, Listing Short, Team & Fund Exit, Upgrade Fade, HLP, the shared account, the three do-not-hold accounts (list, loan rates, weights), Discount Snapback's prices, costs and
dividends. The stock accounts decide the same today as in their ledgers (Leaders, Trend State, Rescue, Neural, Vote from its seed, Engines, Crowd Clock, Auction Clock, Lock-up Fade). Those that
have not traded were right not to: Crash Net's deepest fall was 3.1 of the 5 units it needs, Cascade -2.5% of -9%, Prize Fade had no event, PNUT's perp is closed, bitcoin (47,040) is under its 200-day
average (68,607). Jakarta was closed on 24 December, so the Vote Book's six orders fill on 28 December.

## Not checked
Watched Winners' voters one by one, Insider Scorecard's scores, the two Filing Drift accounts' parsing, Kick-off Short's model, the Taiwan books and the two nine-book Jakarta accounts (not started), and
Winter and Snapback Shield (repaired by another tab today). Two days of trading prove that the machines run, not that the strategies earn.

## Run
From the project folder, through `scripts/heavy.py`: `env.py` is the read-only harness; `targets.py`, `sim.py` (daily books), `funds.py`, `stale_nav.py`, `stocks_replay.py`, `ban_check.py`, `loose.py`, `rotation.py`,
`crash_avg.py`, `crash_trades.py`, `crash_mark.py`, `ul/avg80.py`. For Venue Fade in `vf/`: `load.py` first (rebuilds a 1 GB panel, deleted after use), then `veto.py`, `fills.py 900`, `late.py`, `avg.py`, `judge.py`, `placebo.py`, `dec.py`.
