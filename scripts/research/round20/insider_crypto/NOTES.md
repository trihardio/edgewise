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
