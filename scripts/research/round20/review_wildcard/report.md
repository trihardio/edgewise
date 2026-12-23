# Review of the wildcard lab, round 20 (2026-12-23)

Each rule was rebuilt from its description and the raw downloads with new code (`fan_*.py`, `up_*.py`, `prize_*.py`, `fade.py`, `px.py`, `union.py`) before the lab's scripts were opened. All figures are rolling, after costs, 1x.

| Claim | Lab | Rebuilt | Verdict |
|---|---|---|---|
| Kick-off short, $5,000 | 34.4% a year, Sharpe 2.91, worst fall 1.8% | 32.8%, 2.45, 8.0% | HOLDS, but it is worth about $1,000 a year in total |
| Upgrade fade | 18.0%, 0.94, 22.0% | 18.7%, 0.90, 19.7% | HOLDS, modest; expect 5 to 10% |
| Prize fade | 36.1%, 1.17, 33.4% | 31.8%, 1.35, 21.4% | HOLDS as a moonshot; lost 16% in the last 12 months |

| Year | 2022 | 2023 | 2024 | 2025 | 2026 (to 21 Dec) |
|---|---|---|---|---|---|
| Kick-off short | | | +26.9 (from 19 Jan) | +38.8 | +30.2 |
| Upgrade fade | +18.2 | +36.6 | +20.7 | -0.9 | +21.3 |
| Prize fade | | -0.3 | +30.6 | +169.3 | -14.4 |

## 1. Kick-off short
- **The effect is real.** 3,061 matches and race starts since 2021: the token falls against Bitcoin in 6 hours (t -15) and 24 hours (t -14); Champions League knock-outs -3.6%. My own ridge, costs and yearly choice on the lab's eight tokens: 32.0% a year on $5,000, Sharpe 2.67, worst fall 3.5% (36.5, 27.4, 29.5).
- **Fault found and repaired: the coin list used today's status.** The lab left out BAR, LAZIO and PORTO as "not shortable now". Binance notices show they could be borrowed then: LAZIO and PORTO from 7 October 2022 (until 2 October and 14 December 2026), BAR from 19 January 2024 to 17 April 2026, and SANTOS on margin from September 2022.
  With them in, the return stays (32.8%) and the worst fall goes from 3.5% to 8.0%. Started in 2023 with no dollar limit: 25.3% a year, 2023 only +2.0%.
- **Fills.** Average market sell before kick-off, average market buy at the exit, from trade prints: possible fills. For the three added tokens and early SANTOS (276 trades) I used an estimate from hourly bars; where prints exist it is within 0.03% of them on average.
- **Size is the limit.** Borrow limits confirmed on Binance's public list on 23 December (0.10 to 0.24% a day, below the 0.35% charged). At today's prices they allow $533 to $1,195 a trade. With those dollar limits and today's spreads the rule makes $1,028 to $1,086 a year in each of the three years: about 21% on $5,000, 10% on $10,000. The lab said near $1,500.
- In 2026 the median market selling in the last 10 minutes was $482 for all traders together. The order book now shows 0.4 to 0.6% spread on PSG, CITY, ACM and JUV, and $7,000 to $24,000 of bids within 1%. One tick worse a side: 31.4%.
- Without PSG 21.7%, without Champions League knock-outs 20.5%. Best 10 of 254 days give 53% of the profit. Random matches give 36 against 89 in total. Second half of 2026: +8.1% in my book, +1.4% in the lab's.
- Small things in the lab's code, no real effect: matches without prints on both sides are skipped, a day's trades are scaled together before the last one is known, and the 24 hour rules count 6 hours of borrow in the entry test.
- **NOT CHECKED:** whether the coins can be borrowed on match nights. Nobody can see that in history. It decides whether this earns anything.

## 2. Upgrade fade
- My parser found 611 events, the lab 610; 549 are the same (within 48 hours). My list alone gives 27.1% a year, the lab's list in my engine 14.9%, both joined (671 events, 512 days) 18.7%. The spread shows how much hangs on some 60 events. One of them, SXP in March 2023, cost 113% of its position.
- Average trade, joined: +0.98% at 96 hours (t 2.7), +1.70% at 168 hours (t 2.5), 63 and 67% win. The same coins at other hours: +0.05%, and none of 25 random draws reached the real result (95th percentile 55 against 230 in total, on my list).
- **Weak spots confirmed.** Coins only Bybit announced made nothing at 96 hours (-0.01%, 272 events) and +1.9% at 168. All 150 settings held together: 9.5% a year, Sharpe 0.75. Costs doubled: 8.1% with a 39.5% worst fall (lab 3.8%). One hour late: 13.8%. Without 2023: 14.5%. 2025 made nothing.
- The lab's coin table leaves out 57 Binance perps that never reached the top 150 by volume. Seven of them had 18 usable upgrades, +2.6% on average at 96 hours: leaving them out did not flatter the claim.
- 22 of the lab's 610 events (21 from Bybit) are deposit stops or wallet work, not upgrades. They are in the joined list.
- "1x" means 1x short and up to 1x long beside it, so 2x in positions. December 2026 funding is missing. Notices are read in their final text; if an hour was changed after release, history does not show it.

## 3. Prize fade
- Young coins (under 180 days), joined list of 823 events on 533 days: +2.19% net at 96 hours (t 3.1), 63% win. Same coins 5 to 25 days away: -0.46%; none of 20 random draws reached the real total.
- **It is one year.** Average trade by year: 2023 +1.7, 2024 +1.3, 2025 +3.9, 2026 -0.4%. Without 2025: 3.7% a year (lab -4.6%). Since 22 December 2025: -16%. The 2025 profit came in most months, June to October best.
- All 162 settings together 20.4%; costs doubled 22.1%.
- The early years are thin: of the Binance prize titles my filter finds, no text is on disk for 35 of 48 in 2023 and 49 of 61 in 2024. Those years rest mostly on Bybit.

## Same bet?
None of the three corrected series is close to a round 19 book (highest daily correlation 0.11, 0.18 and 0.22).

## Advice
Paper: kick-off short at real size ($500 to $1,200 a trade), with a borrow check logged before every match. Upgrade fade small. Prize fade: watch only.
Corrected daily returns: `returns_kickoff_short_corrected.csv`, `returns_upgrade_fade_corrected.csv`, `returns_prize_fade_corrected.csv`.
Run order (through `scripts/heavy.py`): `fan_ev.py`, `fan_ticks.py ../wildcard/data/ticks`, `fan_book.py`, `fan_stress.py`, `fan_today.py`; `px.py`, `up_ev.py`, `up_book.py`, `up_cmp.py`, `prize_book.py`, `union.py`, `prize_cmp.py`. Raw data is the lab's `data/` folder.
