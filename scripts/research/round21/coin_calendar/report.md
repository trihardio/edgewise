# coin_calendar: dated events on coins

About 6,800 versions and cells looked at (`trials.csv`), of which 5,376 are one scan of weekly hours. One survivor: **Reopen Fade**, a small-sample MOONSHOT.

## New free data
- `t.me/s/coindar`: 84,000 dated coin events, February 2020 to today, with the real time of every post. 27,000 are on coins in our price store.
- `t.me/s/binance_announcements`: 9,082 posts since 2017. It carried all 65 Binance events of the book, a median of 1 minute after the site.
- KuCoin (14,982 titles, 2019 on) and OKX (3,047) from their documented public APIs. Snapshot.org votes (19,442). OpenDota matches.

## Reopen Fade (`svc1.py`, `swap4.py`)
An exchange closes a coin to swap it, rename it or add a network. When it reports that this is done, coins that were stuck can be sold, and the price sinks for one to two weeks.
- **Event:** a notice of Binance, KuCoin or OKX saying either (A) a token swap, migration, merger, rebrand, redenomination or ticker change is completed, or (B) "completes integration of COIN on NETWORK, opens deposits". Not used: campaigns, stocks, stablecoins, BTC, ETH, BNB, and plain wallet maintenance. One event a coin in 14 days.
- **Trade:** short the coin's perp at the first full hour after the notice, long BTC and ETH for the same dollars (or 15 alts, or nothing). Close after 72, 168 or 336 hours. No stop. Each setting puts 25% of equity on a trade, or 25% x 6% / daily volatility (at most 30%), together at most 1x.
- **Yearly choice:** every January the five settings with the best past Sharpe of 72 (4 filters x 3 holds x 3 hedges x 2 sizes), a fifth each.
- **Costs charged:** 0.05% + 0.10% slippage a side (1% on memecoins), hedge 0.07% a side, real funding on both.

| Year | 2022 | 2023 | 2024 | 2025 | 2026 (to 30 Nov) | All |
|---|---|---|---|---|---|---|
| Rolling, 1x | 5.0 | 11.7 | 0.4 | 91.9 | 1.4 | **18.3% a year, Sharpe 1.27, worst fall 18.2%** |
| Only perps 60+ days old | 5.2 | 11.3 | 0.6 | 22.0 | 8.7 | 9.5%, 0.78, 16.5% |
| All 72 settings, no choice | 6.7 | 14.9 | 8.4 | 65.5 | 8.9 | 19.4%, 1.55, 11.3% |

- **Trades:** 103 on 98 days. At 168 hours +5.2% net (t 3.9), 74% win, median +5.3%, +3.5% without the best five, positive in every year. At 336 hours +7.8% (t 4.7). At 72 hours only +2.0%.
- **Without 2025:** 4.6% a year, about Treasury bills. Costs doubled 19.5%. Six hours late 18.9%, a day late 28.9%. A 25% stop lowers it to 11.9%.
- **Luck:** total +129%. Same coins on other days: 95th percentile +51%, best of 60 draws +77%. Other coins of the same age: +39% and +68%. Bitcoin at the same swings: 1.5% a year.
- **Fresh proof (`fresh1.py`, `fresh2.py`):** 96 events on coins that had no perp then, so no trade used them, on spot bars against BTC and ETH: -6.3% in 168 hours (t -2.3), -11.0% in 336 hours (t -3.8). The same coins 60 and 120 days later: -0.4% and -1.8%. In 2025-26 the 168-hour figure was only about -1%.
- **Leverage:** 2x gives 37.2% a year with a 34.3% fall and a 0.8% chance of losing half in three years; 3x 55.8%, 48.4%, 12.4%.
- **Sameness:** highest correlation with any round 19 or 20 book 0.20 (weekly).
- **Settings for 2027:** 336 and 168 hours, BTC and ETH hedge, equal size, with and without the filter "not down 10% in 24 h", and 336 hours sized by volatility.

### What could break it
1. The sample is small: 98 days, and 2025 made most of the money.
2. I chose the event group after looking at about 25 kinds on all years, and left out plain wallet maintenance after seeing trades. The yearly choice covers the settings, not that decision. The fresh coins are the answer to it, and they were weak in 2025-26.
3. Perps on the first day of a renamed coin (S, HEI, EPIC, NOM) belong to 22 of the 103 trades. They overlap with new-listing shorts in kind, though not in returns, and 0.10% slippage may be too kind there.
4. A rename can close the perp itself. The test closes at the last printed price.
5. KuCoin titles may have been edited after publication: 13% of the "completed" texts I could date name a day more than 1.5 days after the notice's own time.

**Live, free:** the Telegram page of Binance, the KuCoin and OKX announcement APIs, public perp bars and funding. About 20 events a year. Event list: `reopen_events.csv`.

## A warning for a paper book: Upgrade Fade
`up_chk.py`: Coindar lists 221 network upgrades that the book's Binance and Bybit notices do not have. Shorting those lost 0.59% in 96 hours (191 trades), while the ones the book knows made 1.80% (124 trades). In 2024-26 the unknown ones rose 1.5 to 2.9% in a week. The fall seems to belong to the exchange's notice, not to the upgrade, so never widen that book with calendar dates.

## Dead, with the number
- All 37 kinds of calendar event (AMA, conference, mainnet, airdrop, burn, partnership and so on), before, on and after the day: rolling +0.3% a year for the best setting, -1.4% for the best five.
- Listing on one more exchange: -3.0% in a week (t -5.4), but as a book 11.1% a year with a 54% fall, 4.0% at doubled costs, -14.5% in 2026.
- Busy calendars as a ranking: rolling -9.7%. Governance votes: +0.5% in a week (t 2.5) after any vote. Weekly reward hours: nothing in 5,376 cells.
- Kick-off on perps (Roma, Santos, Alpine): 0.3% before costs, equal to the cost. OG Dota matches (415 days): -0.10% in 6 hours (t -0.7). AI coins after Nvidia results: -0.6% in a week (21 events).
- Note only: CHZ fell after all five openings of a men's Euro, World Cup or Club World Cup (-16.7% in a week). Seven smaller tournaments: +3.1%.

## Run it
`tg_dl.sh`, `snap_dl.sh`, `okx_dl.sh`, `kc_dl.sh`, `fresh_dl.sh`, `ctrl_dl.sh` fetch. Then `tg_parse.py`, `cal_parse.py`, `cal1.py` (writes the table that `cal2.py` and `list*.py` read), `swap1.py`, `svc1.py`, `swap4.py`, `fresh1.py list|test`, `fresh2.py`, `fin1.py`, `live1.py`, `picks.py`. Every script goes through `scripts/heavy.py`.
