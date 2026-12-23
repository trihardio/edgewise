---
type: research
status: done
tags: [research, crypto, idx, us, macro, on-chain, round-20]
source: claude
updated: 2026-12-24
---
# Strategies round 20 (2026-12-23)

Rassam asked for a round as large and as free as round 19, but with new data, new uses and new markets, and the survivors on paper. He added a lab for the insider data
of coins during the round. Files: `scripts/research/round20/` (`STATE.md` the log, `results/` every claim and review). Wiring: D-233 and D-234.

**Finished on 24 December 2026.** 17 labs, 25 claims, every claim rebuilt by someone else: 12 HOLDS, 11 WEAKER, 2 BROKEN. Eighteen strategies are on paper (D-233, D-234).
Every dropped idea, 216 of them, is in [[2026-12-24 Round 20 dropped ideas]].

## Reviewed, with the reviewer's own numbers
| Strategy | Market | Verdict | % a year | Sharpe | Worst fall % | On paper |
|---|---|---|---|---|---|---|
| Crash Net | crypto | HOLDS | 18.6 | 1.77 | 5.7 (48 inside one day) | `crash_net.py` |
| Quarter Opener | IDX | HOLDS | 16.4 | 0.99 | 16.9 | `quarter_opener.py` |
| IDX Vote Book | IDX | WEAKER | 38.7 | 2.26 | 22.2 | `idx_vote.py` |
| Miner All | crypto | WEAKER | 21.5 | 1.39 | 13.6 | `miner_all.py` |
| Small-Coin Carry | crypto | WEAKER | 16.0 | 3.55 | 5.6 | `small_coin_carry.py` |
| As-One Seller | crypto options | WEAKER | 6.8 | 1.11 | 9.8 | `as_one_seller.py` |
| Weekend Snapback | crypto | WEAKER | 21.4 in 174 days, not a year | 1.95 | 13.1 | `weekend_snapback.py` |
| Winter Shield | US funds | HOLDS | 22.3 | 1.86 | 21.3 | `us_shield.py` |
| Snapback Shield | US funds | HOLDS | 16.1 | 1.64 | 21.3 | `us_shield.py` |
| Big Money Lean | crypto | HOLDS | 52.7 | 1.84 | 20.8 | `big_money_lean.py`; expect 10 to 30 in normal markets |
| Kick-off short | fan tokens | HOLDS | 32.8 on $5,000 | 2.45 | 8.0 | `kickoff_short.py`; earns about $1,000 a year at most |
| Prize fade | crypto | HOLDS, moonshot | 31.8; corrected later to 28.6 | 1.27 | 24.5 | `prize_fade.py`; 3.7 a year without 2025, lost 16% in the last 12 months |
| Team & Fund Exit | crypto | WEAKER | 28.5 | 1.42 | 18.1 | `team_fund_exit.py` in the simple form: 32.5, worst fall 22.3, always with the 50% stop |
| Taiwan sales, second board | Taiwan | HOLDS, moonshot | 28.2 | 1.00 | 42.7 | `tw_sales.py` |
| Taiwan sales, main board | Taiwan | HOLDS | 25.6 | 1.05 | 61.7 | `tw_sales.py`; plan on 15 to 18 |
| Filing Drift | US small stocks | HOLDS | 21.4 | 1.36 | 40 | `filing_drift.py` in the simple form: 19.2, worst fall 21 |
| Upgrade fade | crypto | HOLDS | 18.7 | 0.90 | 19.7 | `upgrade_fade.py`; expect 5 to 10 |
| Watched Winners | IDX, coins, US | HOLDS | 16.8 | 1.17 | 16.7 | `watched_winners.py`; attention itself adds little |
| Physical book | commodities | WEAKER | 5.5 above bills | 0.74 | 19.1 | no: needs a free key, nothing earned since 2023 |
| Paper Sellers short | US stocks | WEAKER | 1.9 | 0.34 | 23.3 | no: below Treasury bills |
| ETF money | bitcoin | WEAKER | 5.2 | 0.32 | 24.8 | no: 3.3 to 11.7 with the start date alone |
| Exchange drain | crypto | WEAKER | 4.6 | 0.56 | 11.6 | no: 0.2 a year at double costs |
| Index Exit Auction (MSCI removals) | IDX | WEAKER | 1.0 | | 30.3 | no: below Treasury bills |
| Miner New | crypto | BROKEN | 2.6 | 0.23 | 22.8 | no |
| Reverse carry | crypto | BROKEN | 8.6 | | 0.5 | no |

The lab idx_regime tried 15,429 versions and claimed nothing.

## What the reviews found
- **A file that exists is a signal.** The open-interest and long/short files of round 11 were downloaded only for months a coin was in the top 100, plus the month before.
  Having a value therefore says "about to enter the top 100": Sharpe 5.6 before costs at ranks 101 to 150. It made Miner All look like 31.6% instead of 21.5% and broke
  Miner New. Flow Machine of round 19 reads the same files; a check on 23 December found it clean (31.8% a year as tested, 32.6% with the facts hidden, 31.9% without them).
- **R.npy and r.npy are one file on this Mac.** The disk ignores capitals, so the lab of the IDX Vote Book overwrote its prices with its returns.
- **"Day average" was the closing price** in the Quarter Opener lab. At the true average the result is a little better.
- **ETF flow figures are not final at 04:00 UTC**: 4% of dated copies were final by then, 95% by 08:00 to 10:00.
- **A short that is resized for free hides ruin.** Team & Fund Exit reset every short to 10% of the account every 4 hours at no cost. One coin (RAVE, April 2026) rose
  18-fold in a week; held as sold, that single short wipes the account out. A coin rises more than 500% in a week about 5 times a year, so the stop is part of the strategy.
- **One character lost a trade.** The reader of posts did not see `#Bitget` as an exchange because of the `#`, and so skipped exactly that coin.
- **Coins dropped because they cannot be shorted today** made Kick-off short look safer: worst fall 1.8% with today's list, 8.0% with the list of each date.
- **Buying at an old price.** 66 of 1,042 Filing Drift picks were bought on days without a price. Waiting for a printed one raises the worst fall from 28% to 40%.
- **An index without dividends is too easy to beat.** Against the Taiwan market with dividends, at equal swings, both Taiwan books are about level since 2015.
- **Attention is a small helper.** The same books as Watched Winners without page views make 13 to 18% a year; the views added 0.9% in the blind rebuild and about 5% with
  the lab's smoothing.

## The portfolio
Six books in three accounts: Flow Book v2, Big Money Lean, IDX Vote Book, IDX Neural Three, US Engine A and Filing Drift (moonshot without Filing Drift). Full text:
`scripts/research/round20/portfolio/report.md` and `review.md`.

| Reviewer's numbers | Steady | Aggressive | Moonshot |
|---|---|---|---|
| Tested, books chosen each January from the past: a year / worst fall | 26.8% / 9.7% | 31.8% / 10.3% | 33.3% / 10.6% |
| Tested with today's six books (mostly hindsight, do not quote) | 44.7% | 61.6% | 76.6% |
| **Planned a year, middle (1 in 20 to 19 in 20)** | **14% (-3 to 34)** | **20% (-5 to 49)** | **23% (-8 to 62)** |
| Worst fall in 3 years, middle / 1 in 20 | 14% / 32% | 17% / 43% | 21% / 54% |
| Chance of falling by half in 3 years | 0.1 to 0.2% | 1.6% | 8% |
| If Flow Book earns nothing | 10% | 10% | 9% |

- Against round 19's mix this adds about 2 to 3 points of planned growth a year with smaller falls. Filing Drift and the IDX Vote Book bring most of it.
- The moonshot is not worth it above 1.75x crypto: aggressive plans the same 20% a year with less chance of losing half.
- Big Money Lean gets no more money until paper confirms it: without 2026 the reviewer plans 3% a year for it, not 15%.
- The IDX Vote Book replaces 52-week Leaders, Trend State and Neural Rank in a real account. The Shields replace Discount Snapback. On paper they all run side by side.
- These are plans for later. Nothing here is real money.

## Found while putting them on paper
- **Prize Fade was tested too kindly.** 183 of the 597 tested starts stood at another hour than the notice allows, most of them before it was out. Counted from the notice: 28.6% a year, worst fall 24.5%.
- **Taiwan's sales pages are closed to scripts** (`mopsov.twse.com.tw/robots.txt`), and the lab had read its history there. The paper book reads the exchange's open data files, whose November figures
  are all equal.
- **Three weak spots in shared code**, fixed with tests (D-234): a cut-off Binance price list would have closed whole books, one stock could block the repair of a lost Yahoo day, and books that
  trade at the close did not know New York's early closes.

## What to try next
- **Costs first.** Filing Drift stands or falls with its real spreads: read the paper fills in March, after the busy filing weeks.
- **Big Money Lean** on OKX data for all coins (174 were left), and with a cap on what one coin may earn or lose.
- **Team & Fund Exit** with BlockBeats from November 2024 on: more posts, and a check on the losing year 2026.
- **Taiwan on the day each company publishes** instead of on the 11th: a signal one month late made 15.2% instead of 22.8% in the lab, so earlier may be worth more.
- **The filings of Paper Sellers as a do-not-buy list** for the long US books. It needs no borrowing.
