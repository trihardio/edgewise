# insider_crypto lab, round 20 (started 2026-12-23 21:25)

Folder was empty at the start (nothing from the afternoon run was on disk).

## Already done elsewhere, do not repeat
- Exchange drain (DefiLlama exchange balances): claimed by lab onchain, review WEAKER.
- Hyperliquid vault picking: round 19 frontier, 0 of 66 set-ups made money.
- Token unlock shorts: on paper since round 19.
- Binance top-trader baskets: round 11 (continuation loses, retail contrarian about 1.0 Sharpe but zero without best 10 coins). Files only for
  top-100 member months: having a file leaks the future (review_alpha_miner). Mask to members of that month.

## Angles here (all new)
1. Public Telegram channels with dated, human-labelled wallet posts (labels as known that day): t.me/s/spotonchain, OnchainLens, whale_alert_io.
2. GMX: every account's trades on chain, so accounts can be picked on earlier months only.
3. Bitfinex margin longs/shorts (whales on margin), minute history since 2016, not revised.
4. ERC-20 insiders: first receivers of the supply, their balances and sends to exchanges, from public nodes.
5. DefiLlama treasuries (own token quantities).
6. Binance whales against crowd, masked panel.

## Log
- 21:50 Downloads: `fetch_tg.py` (Lookonchain done 7,292 posts from 2024-08-06; OnchainLens, ai_9684xtpa, whale_alert running), `fetch_gmx.py` done (1.54M changes over $10k,
  25,529 accounts, 2023-07 to 2026-12-23), `fetch_bfx.py` running (leaderboard + margin longs/shorts), `fetch_chain.py` running (seeded random coins), `fetch_tre.py` done (30 coins).
  Sources refused: Blockscout 403, publicnode archive needs a token, DefiLlama /treasuries 402.
- GMX persistence (`sk.py`): accounts ranked on earlier marked profit do NOT earn next month. Top 10%: -3.0 bp a day (t -0.7) by dollars, +1.8 (t 0.3) by t-stat. Losers do not lose either.
- Treasury shrink (`s2_tre.py`, 30 coins): after a 2% fall in 7 days the coin does -2.8% in 7 days against -0.8% normally. Event book: `s3_tre_event.py`.
- 22:20 Treasury event book: short 7 days after a treasury lost 2%+ of its own token in 7 days, hedged BTC/ETH: +10.8% a year, Sharpe 1.0, 245 trades, same coins on random dates
  as good in 4.5%. Treasury grew, long: +3.85% a trade (110). Median of 36 hedged versions 0.39.
- GMX follow (`gs.py`, 126 versions): median Sharpe -0.17. Exception: top 100 accounts by t-stat of daily profit, all 6 forms 0.86 to 1.18. Fading the whole GMX crowd loses badly (-1.5):
  following the crowd is untested, do that next. Rolling best 5: +3.2% a year.
- Lookonchain (`s1_events.py`, `s4_tg_book.py look`): coin reported sold or sent to an exchange, short 7 days, hedged: 318 trades, avg +1.60% after costs; same coin random date -0.86%
  (0 of 100 as good), look-alike coin same date -1.12% (1 of 100). As a 10%-a-trade book only +6.9% a year, Sharpe 0.38. Reported buys are worth nothing (long loses).
- Fresh proof planned: OnchainLens (other writer), BlockBeats Chinese feed 2022-01 to 2024-11 (`fetch_bb.log`), December 2026.

(Log times above are about 25 minutes too late: the clock was guessed. From here they come from `date`.)
- 22:15 OnchainLens, rule frozen from Lookonchain: 370 trades, avg +1.32%, win 59%; controls -0.46% (0 of 100 as good) and -0.67% (6 of 100).
- GMX step 3 (`gs2.py`): following the whole crowd on BTC/ETH/SOL Sharpe 0.6 to 1.1, but both it and the top-100 group earn nothing one day late; rolling best 5 of 180: +4.9% a year.
  100 random accounts with the same rule: Sharpe -0.22, sd 0.57. A one-day signal: look at 4-hour steps next.
- Pooled design (`s5_design.py`: Lookonchain + OnchainLens + ai_9684xtpa, Aug 2024 on, 216 versions): 642 spot-sell shorts, 7 days, hedged: avg +2.00%, t 3.1, win 61%.
  Hot coins (up over 20% in 7 days) +6.35%, wild coins (daily swing over 8%) +6.26%, team or fund posts +2.58%. 2024 -0.57%, 2025 +3.84%, 2026 +1.08%.

### Written down BEFORE reading any BlockBeats post older than August 2024 (22:19, archive was at 2024-09-03)
Test period: 2022-01-01 to 2024-08-05, channel theblockbeats, parser `zh.py` unchanged, coins outside BTC/ETH/SOL with over $2M a day.
- MAIN RULE "Insider Exit": every post that says a wallet sold a coin or sent it to an exchange (not perp shorts), short the coin from the first 4-hour open 10+ minutes later,
  size 10% of the account x (5% / the coin's daily swing), at most 20%; equal parts held 7 and 14 days, equal parts hedged with BTC+ETH and with the 10 look-alike coins. Gross at most 1x.
- H1: the plain 7-day trade, hedged BTC+ETH, earns more than 0 after costs and more than both controls (moved dates, look-alike coins).
- H2: coins up over 20% in the 7 days before pay more than the rest. H3: posts naming a team, foundation, fund or market maker pay more than the rest.
- 22:33 GMX at 4-hour steps (`gs3.py`): the crowd's change over a day leads BTC/ETH/SOL (correlation +0.025 at the next bars, gone after 12 to 16 hours). Sharpe 1.4 to 1.7 before costs,
  0.4 after. DEAD as a book. Top accounts: no steady lead at any lag.
- Insider wallets on chain (`c1_chain.py`, 44 random coins, 5,532 sends): ANY send out of a first-holder wallet says little: 7 days -0.1% to -1.1% (t under 1.2), 30 days -2.5% to -4.6% (t up to 2).
  Next: keep only sends that reach an exchange (look one hop further, labels from data/onchain/tagpacks).
- 22:28 Bitfinex leaderboard (`bf_board.py`, 270 versions): the API stamp is the START of the 3-hour window, values are from its end (checked against price in 4 years): add 3 hours or it reads the
  future. After that 72% of rows give a readable BTC position, but following or fading the winners makes nothing: rolling -3.6% a year, median Sharpe -0.2. DEAD.
- 22:41 December 2026 prices and funding joined to the panel (`fetch_dec.py`, 517 coins to 2026-12-23 12:00).
- Treasury proof (`s3b_tre_roll.py`, 216 versions): shrank 249 trades +1.46% (t 1.2), but -0.5% without the 5 best coins; rolling +0.8% a year. Grew: +3.8% a trade (113), -1.3% without 5 best coins.
  Both together rolling +11.1% a year, worst fall 28.6%, flat in 2026. Too few coins (30): not a book. DEAD for now, retry with more treasuries.
- Binance whales against the crowd (`b1_whale.py`, 50 versions, top 100 members of each month only): long coins where top traders' POSITIONS are longer than all accounts (lean) or than the top
  traders' own account count (size): 3-day hold +22% a year, Sharpe 1.2, up in 2023, 2025, 2026, flat 2024. Fading loses. Rolling best 5: +10.9%, Sharpe 0.82, worst fall 14.7%.
- 22:44 Whale lean step 2 (`b2_whale.py`, 168 versions): lean + size, top and bottom fifth, 3 days: +27.7% a year, Sharpe 1.33, worst fall 14.6%, t 2.6, one day late 1.07. Half of it survives after
  taking out momentum, funding, volatility and volume (Sharpe 0.75 to 0.83). Members of a month come from the month before (92 to 99 of 100 match): no hindsight there. Closest round 19 book: Flow Book v2, 0.18.
  Rolling one-sided grid +19.6% (Sharpe 1.02), 2x cost +7.7%. The side was already known from step 1, so `b3_whale.py` lets the chain choose follow or fade itself, adds bands to cut turnover, and
  uses November and December 2026 (`fetch_met.py`) as fresh proof.
- `fetch_hop.py` done (1,105 sends), test in `c2_hop.py`. BlockBeats download at 2023-12, one-shot test script `s6_fresh.py fresh` waits for it.
- 23:08 Whale lean step 3 (`b3_whale.py`, 486 versions, follow and fade): median follow Sharpe 1.1, median fade -1.76. Average of all 243 follow forms, nothing chosen: +23.2% a year, Sharpe 1.26,
  worst fall 18.2% (2023 +17, 2024 -7, 2025 +28, 2026 +62). Fresh: November -2.3%, December +8.3%. Rolling best 20 (side chosen by the chain): +17.7%, Sharpe 0.90, 2x cost +8.8%; best 5: +12.8%.
- 23:08 Chain sends (`c2_hop.py`, `c3_hub.py`): sends to LABELLED exchange wallets say nothing (71 events, 7 days +1.3%). Sends to an address that was already a hub that day (200+ transfers of the
  token): 7 days -2.6% (t -3.2, 197 events, 19 coins); sends to a non-hub -0.25%. As a hedged short: +1.2% a trade, same coin on moved dates as good in 12%.
  Rule kept as is: 0.05%+ of supply from a first-holder wallet to a 200+ hub, short 7 days. Fresh proof: coins that were not in the first 55 (`fetch_hop2.py new`, then `c3_hub.py new`).
- 23:13 Whale lean step 4 (`b4_whale.py`): mix of 36 forms +27.7% a year, Sharpe 1.41, worst fall 18.7%, 2x cost +18.6%, 3x +10.1%, one day late +22.2%, filled 04:00 UTC +24.3%, beta 0, weekly t 2.6,
  coin names shuffled as good 0 of 100. Weak points: 10 of 553 coins make two thirds of the profit, and most of it came from October 2025 on (before: about 9% a year). Flow Book v2 correlation 0.17.
- Bitfinex margin longs (`bf.py margin BTC`, 216 versions): fading a rise in whale longs looks good on the whole sample (Sharpe 1.3, long only) but rolling makes +5.7% a year, worst fall 38.8%. DEAD.
  ETH series not downloaded (stopped, not needed).
- 23:22 Whale lean data checks (`b5_check.py`): archive equals the live API (median gap under 0.2% on 3,900 values), nothing stale, nothing missing since 2023 (2022: 85% empty, so the test starts December 2022).
  Chain where only the side is chosen: +24.7% a year, Sharpe 1.25, 2x cost +16.5%, without 2026 +9.2%. Before October 2025 +4.8% a year, after it +79%: most of the money is recent.
  `final_whale.py` writes returns_big_money_lean.csv (chain, best 20 of 486) and returns_big_money_lean_average.csv (all follow forms). Highest correlation with a round 19 book 0.18.
- 23:30 Fresh venue: OKX's own top-trader ratios (`fetch_okx.py`, `o1_okx.py`), about 200 days. OKX stamps a day with its start: the value is from the end of it.
- 23:38 OKX fresh venue, last 200 days (`o1_okx.py`): the same 243 follow forms, nothing refitted, traded at 04:00 UTC: +16.5% in 191 days, Sharpe 1.77, worst fall 5.2%, 243 of 243 forms positive,
  t 1.3; daily correlation with the Binance version only 0.27. OKX history goes back to 2024-03-22: `fetch_okx2.py` loads it (544 coins asked, delisted ones are refused by OKX), test `o2_okx.py`.
- 23:42 Hub rule on 44 fresh coins (`c3_hub.py new`, 206 sends): 7 days +1.0% (t 0.8), short loses 0.42% a trade. The first sample was luck. On-chain first-holder sends: DEAD.
- 23:48 Gate.io is a third venue with its own top-trader ratios: from 2023-10-11, one request a coin, DELISTED COINS INCLUDED (`fetch_gate.py`). Same clock as OKX: a day's stamp is its start, the
  value is its end (checked against hourly values). Test: `o3_venues.py` (same 243 forms, no refit).
- 23:58 ONE-SHOT TEST on BlockBeats before August 2024 (653 sell posts, most from 2023-24): MAIN RULE FAILS: -1.8% a year, Sharpe 0. H1: +1.10% a trade (t 1.5), beats moved dates (0 of 100) but not
  look-alike coins (26 of 100). H2 (hot coins) NOT confirmed: +0.41%. H3 CONFIRMED: posts naming a team, foundation, fund or market maker: 131 trades, +3.86%, t 3.9, win 69%, against look-alikes
  +2.48% (t 2.7); the rest +0.25%. Next: `s7_team.py`, team and fund posts only, with a rolling choice.
- 23:58 THREE VENUES (`o3_venues.py`, `o2lib.py`), 243 frozen follow forms, 04:00 UTC fills, November 2023 on: Binance +31.8% (Sharpe 1.48), GATE +42.6% (1.86, worst fall 14.2%, weekly t 3.2, delisted
  coins included, all forms positive, 2024 +18, 2025 +49, 2026 +69), OKX +37.8% (1.40, few coins loaded so far). Ranks added: +48.5% a year, Sharpe 1.94, worst fall 15.5%, 2x cost +41.4%, a day late +40.2%.
  Before October 2025 only +10.8% a year (Sharpe 0.67). Next: rolling chain, coin concentration, sameness, liquidity.
- 00:06 TEAM & FUND EXIT (`s7_team.py`, 108 versions, short and long, team, rest and all): 370 trades 2022-12 to 2026-12, 7 days hedged: +2.58% after costs, t 3.5, win 68%; 14 days +5.0%, t 5.5.
  Controls: moved dates -1.1% (0 of 200 as good), look-alikes -0.9% (0 of 200), other sell posts +1.3% (3 of 200). Rolling best 5: +26.0% a year, Sharpe 1.47, worst fall 16.4%, 2x cost +19.3%,
  without 2025 +14.4%; 2024 +34, 2025 +53, 2026 -3. Average exposure 17%. Worst trade -105% (a squeezed short).
- 00:06 BIG MONEY LEAN, three venues (`o4_venues.py`): rolling best 20 of 486 (July 2024 on) +46.4% a year, Sharpe 1.79, worst fall 18.4%, 2x cost +33.9%, without 2026 +31.2%. Weak points: without the 10 best
  of 520 coins 13.8% a year is left of 43.8% (before costs); after taking out momentum, funding, wildness and volume +19.7% (Sharpe 1.17); 30 most traded coins do best, ranks 31-60 nothing.
  Left: `o5_checks.py` (outliers), stops for the team book, mix of the two, final files, report.
- 00:16 Last checks (`o5_checks.py`). Final mix = Binance + Gate (both cover all 100 members); OKX is a separate witness. Binance + Gate +45.1% a year, Sharpe 1.83. WHERE THE MONEY IS: coins with a year of
  prices only +3.8% a year; without the wildest fifth +10.1%; each coin-day cut at 30% +25.8%, at 15% +8.8%. So it is a bet on young coins with huge moves: the big traders are on the right side of pumps.
  Team book: stops do not help (14 days +31%, stop 20% +20.6%). Worst trades NEIRO -105%, POPCAT -58%, DIA -57%. Correlation of the two books 0.01; half each +35.8% a year, Sharpe 2.2, worst fall 10.7%.
- 00:32 FINISHED. Final numbers in report.md. OKX history loaded for a random 370 of 544 coins (`fetch_okx2.py` resumes): OKX alone +37.2% a year, Sharpe 1.71, and +26.8% before October 2025.
  Left for later: load the rest of OKX; BlockBeats November 2024 to now (more posts for book 2); fix "sold A to buy B" in `parse.py` (B is marked as sold).
