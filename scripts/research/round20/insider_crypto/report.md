# Insider crypto lab, round 20 (24 December 2026)

Rassam's question: can we trade with the insiders, using large wallets, exchange flows, smart money and token holders? Two of the four pay: smart money (the exchanges' top traders) and token holders (teams and funds selling). Single large wallets and exchange flows did not. About 4,800 different versions and event looks (`trials.csv`: 4,657 different rows, some logged more than once).

## 1. Big Money Lean (WIN, with one big warning)
**Rule.** Binance, Gate and OKX publish how their top traders stand (long against short, by position size and by number of accounts) and how all accounts stand. Lean = log(top traders' position ratio) - log(all
accounts' ratio). Size = log(top traders' position ratio) - log(top traders' account ratio). Each day rank the 100 perps that traded most in the month before. Long where the big money is longer than the
crowd, short where it is shorter, half the account a side. Values at 00:00 UTC, trades on Binance perps at 04:00 UTC, 0.15% a side on every change, real funding.
Versions: 3 facts (lean, size, both) x average over 1, 3 or 7 days x best 10, 20 or 30% x exit band 0, 10 or 20% x held 1, 3 or 7 days = 243, each also upside down (486). Final book: ranks of Binance and Gate added.
Every 1 January and 1 July it averages the 20 versions with the best Sharpe so far.

| | a year | Sharpe | worst fall | by year | 2x cost |
|---|---|---|---|---|---|
| **Rolling choice, July 2024 on** | **+51.8%** | 1.83 | 23.6% | 2024 H2 -2, 2025 +47, 2026 +96 | +38.7% |
| All 243 averaged, nothing chosen, Nov 2023 on | +45.1% | 1.83 | 17.1% | 2023 +3, 2024 +7, 2025 +50, 2026 +94 | +38.1% |
| Binance alone (where it was found) | +31.8% | 1.48 | 18.6% | 2024 -6, 2025 +51, 2026 +58 | +25.4% |
| **Gate alone (never looked at before, dead coins included)** | **+42.6%** | 1.86 | 14.2% | 2024 +18, 2025 +49, 2026 +69 | +35.6% |
| OKX alone (never looked at before, a random 42 coins a day, listed coins only) | +37.2% | 1.71 | 9.9% | 2024 +20, 2025 +43, 2026 +38 | +30.6% |

- **Luck:** coin names shuffled: 0 of 40 as good on each venue. Weekly t 2.7 (rolling) to 3.1. A day late +37.2%. No market direction in it (beta 0; all coins lost 11% a year). Without the best year +27.2%.
- **Warning:** the money comes from young coins with huge moves. Without the 10 best of 512 coins (LAB, PIPPIN, MYX, BEAT, RIVER, SIREN...) 14% a year is left of 45% before costs. Coins with a year of history make
  +3.8%. Before October 2025 the book made +10.3% a year. It is down 12.8% since 1 October 2026 (December +3.4%).
- **Leverage** (all 243 averaged): 2x +101%, worst fall 32%, chance of losing half in a year 0.2%. 3x: 44% and 2%. These use past days, so a squeeze larger than any so far is not in them.
- **Same as:** nothing in round 19. Highest: Unlock Short -0.22 weekly; Flow Book v2 0.19 daily.

## 2. Team & Fund Exit (WIN)
**Rule.** Public Telegram posts by on-chain watchers: Lookonchain, OnchainLens, ai_9684xtpa and BlockBeats (Chinese). Take a post that names a team, foundation, treasury, fund or market maker AND says a coin was
sold or sent to an exchange (word lists in `parse.py`, `zh.py`; perp trades, BTC, ETH and SOL left out; coin trades over $2M a day). Short the coin at the first 4-hour open at least 10 minutes later, 10% of the
account a trade, half BTC and half ETH long against it, 7 to 14 days. Labels are the writer's on that day, so there is no hindsight in them.
Rolling choice between 108 versions (team, others or all posts; sale over $1M or any; 3, 7, 14 days; three hedges; short or long), best 5, every half year. It picked team posts and shorts every time.

- **Rolling: +26.0% a year, Sharpe 1.47, worst fall 16.4%** (2024 +34, 2025 +53, 2026 -3), with 17% of the account in use on average. 2x cost +19.3%. Without 2025 +14.4%. A day late still works.
- **370 trades, 289 days, 106 coins:** +2.58% each after costs over 7 days (t 3.5), 68% won. Moved dates -1.1% and look-alike coins -0.9% (0 of 200 as good). Other sell posts +1.3%.
- **Fresh proof:** the idea came from posts after August 2024, was written down, then tested once on BlockBeats before August 2024: 131 trades, +3.86%, t 3.9. The wider rule "short anything a whale sells" failed that
  same test (-1.8% a year), so only teams and funds count.
- **Weak points:** a short can be squeezed (NEIRO -105%, POPCAT -58%); stops made it worse. 2026 is flat. Deleted posts cannot be seen.
- **Same as:** Failed Bounce 0.26 daily, 0.29 weekly. Correlation with book 1: 0.01. Half each: +38.4% a year, Sharpe 2.2, worst fall 11.4% (weights not optimised, but put together afterwards).

## What did not work
See the list in `NOTES.md`: GMX accounts with a good record do not stay good (25,529 accounts); Bitfinex leaderboard and margin whales; first-holder wallets sending tokens out (looked good on 55 coins, failed on 44 new
ones); treasuries losing their own tokens (30 coins, too few); following reported whale buys.

## Live sources, free, no key
- Book 1: `fapi.binance.com/futures/data/topLongShortPositionRatio`, `topLongShortAccountRatio`, `globalLongShortAccountRatio` (`period=1d`); `api.gateio.ws/api/v4/futures/usdt/contract_stats` (`interval=1d`).
  About 400 small requests at 00:10 UTC. The Binance API equals the archive (gap under 0.2%). Gate and OKX stamp a day with its START.
- Book 2: `t.me/s/lookonchainchannel`, `OnchainLens`, `ai_9684xtpa`, `theblockbeats`, once every 30 minutes, 4 pages.

## Recorder to build (no history exists)
1. **Hyperliquid accounts:** on the 1st of each month save the whole leaderboard with its date. Choose 200 accounts from that file only. Save their positions (`clearinghouseState`) every hour. After six months the
   follow test needs no hindsight.
2. **Posts:** save each post with the minute it was first read, and read it again after a day: that shows edits and deletions.
3. **Ratios:** save the daily Gate, OKX and Binance values as first seen, to measure later corrections.

## Code
`o3_venues.py`, `o4_venues.py` (book 1, with `o2lib.py`, `b1_whale.py`, `b3_whale.py`), `s7_team.py` (book 2, with `evbook.py`), `o5_checks.py`. Returns: `returns_big_money_lean.csv`, `returns_team_fund_exit.csv`
(rolling), `returns_big_money_lean_venues.csv`, `returns_team_fund_exit_plain.csv` (fixed rules).
