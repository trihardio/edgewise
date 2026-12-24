# Review of coin_calendar: Reopen Fade

**Verdict: HOLDS, as a MOONSHOT on a thin sample.** The rebuild was written from the rule text and the raw notice and price files before the lab's code was opened. Plan on about 8% to 12% a year, not 18% or 28%: 2025 alone made most of the money.

| 2022 to 30 Nov 2026, 1x, after costs and funding | a year | Sharpe | worst fall | 2022 / 23 / 24 / 25 / 26 | without 2025 |
|---|---|---|---|---|---|
| Lab's claim | 18.3% | 1.27 | 18.2% | 5.0 / 11.7 / 0.4 / 91.9 / 1.4 | 4.6% |
| Lab's events (99 of 103), my simulator | 20.5% | 1.23 | 19.8% | 4.0 / 10.3 / -1.6 / 128.9 / -3.2 | 2.3% |
| **My own events (109) and simulator** | **27.9%** | **1.64** | **11.3%** | 6.4 / 9.2 / 19.8 / 140.5 / 0.1 | 8.9% |
| Mine, perps 60+ days old (87) | 12.3% | 0.94 | 21.0% | 5.8 / 9.3 / 8.8 / 27.3 / 10.7 | 8.8% |
| Lab's events, perps 60+ days old | 7.6% | 0.63 | 22.8% | 4.6 / 10.4 / -0.1 / 23.0 / 0.9 | 4.0% |

## Where the gaps come from
- **Same trades.** 94 of the lab's 103 events are in my list. 93 have the same hour, and those agree on the 168-hour net to under 0.01 each. Mean of the matched trades 5.90% against 5.84%.
- **Two of the lab's trades could not be filled.** It shorts LITUSDT on 2025-02-13 and 2025-03-03 (+0.9%, -12.2%). That perp had stopped trading (zero volume, flat 0.592); only the hedge moved. The new HEI perp is booked beside it. Leaving them out helps the claim.
- **Two trades are not on Binance.** GPT (2023) and CRO (2025) come from the Bybit part of the price store. The lab names only Binance as its price source.
- **The lab's title filter misses notices.** "Completes Integrations of" (plural), "(KAVA) EVM Integration" and similar add 16 events after I removed two wrong mappings of my own. They average +3.8% net at 168 hours, and the lab had not seen them.
- **2025, 92% against 129% on the lab's events.** The trades are equal: "any, 168 h, BTC/ETH, equal" makes 121.8% in the lab's code and 125.8% in mine. The yearly choice falls on other settings, because the lab measures volatility over 168 hours and I use 30 days.

## Attempts to break it
- **Future data:** none found. Entry is the open of the first full hour after the notice. 60 of my 76 Binance titles match the Telegram channel word for word: median 1.1 minutes after the site, 90% within 3.4, worst 39. The other 16 were not checked there.
- **Delisted coins:** in the store. Flat bars after a delisting were masked.
- **Luck, 200 draws each:** net at 168 h is 5.78%. The same coins on other days average -0.60% (95th percentile 2.17). Other coins of the same age at the same time average 0.19% (3.90). For perps 60+ days old: 3.66% against 95th percentiles of 2.10 and 3.06. At 336 h it beats 99% or more of the draws.
- **Few trades:** 109 trades on 103 days, mean 5.78% net at 168 h, t 4.3, 75% win. Before I removed the two wrong mappings, the mean was 4.0% without the best five and 2.9% without the best ten.
- **Perps 60+ days old:** costs x2 10.9%, 6 h late 11.1%, 24 h late 14.9%, 25% stop 8.0%, no KuCoin 12.8%, 2x size 23.7% with a 39.1% fall. Swaps alone 4.1%, new networks alone 8.0%.
- **New perps:** 23 of my 111 trades are on perps under 60 days old, 11 of them in the first two days, and those 11 average +14.8%. The first hour traded 3 to 34 million dollars, so a small fill is realistic. One extra percent of slippage a side on them leaves 26.0% a year.
- **Fresh sample (coins without a perp), recomputed from the lab's downloaded bars:** 96 events, -6.3% in 168 h (t -2.3), -11.0% in 336 h (t -3.8). For 2025-26 I get -4.6% (t -1.9, 26 events); the lab wrote about -1%. 188 wanted events after 2020 have no bars, so this sample leaves out many names.
- **Sameness:** highest weekly correlation 0.25 (round20/idx_improve/returns_idx_vote_book.csv).

## What stays weak
- The event group was picked after looking at about 25 kinds on all years. The fresh sample and the 16 unseen events answer that only in part.
- 2026 is about flat with new perps in, and 2025 supplies most of the total.
- Losses can be large: FET -43%, TRB -33% in one week. There is no stop.

## For the paper book
Use the ticker only if its perp printed volume in the last hour, take the new ticker after a rename, and match "Integration" and "Integrations".

## Not checked
KuCoin and OKX titles edited after publication, the +0.8% ruin figure, the 2x and 3x figures on all perps, and the lab's wider list of about 6,800 versions.

Files: `ev1.py`, `ev2.py` (events), `panel.py`, `sim.py` (rebuild), `stress.py`, `plac.py`, `young.py`, `fresh.py`, `tg.py`, `cmp.py`, `gap*.py`, `dead.py`. Returns: `returns_reopen_fade_corrected.csv` (my events, same as `returns_mine.csv`), `returns_labevents.csv`, `returns_perps60.csv`.
