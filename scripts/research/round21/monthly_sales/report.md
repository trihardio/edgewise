# monthly_sales: Taiwan sales bought on the day each company publishes (24 December 2026)

**One survivor, and it is an upgrade of round 20's two Taiwan books, not a new bet** (daily correlation 0.85 and 0.81). Tier: WIN as an upgrade. Run it instead of them or beside them on
paper, never with extra money.

## What was built
`tw_sales_publication`: both Taiwanese boards in one account. When a company's own sales notice is out (Anue notices, stamped to the second, 167 months; 08:30 cutoff), its score changes and
the book trades at that day's 09:00 open. Without a stamp the name waits for round 20's monthly entry day. The score is 17 ranked facts (sales surprise, sales record, growth on
several spans, Lunar-New-Year-proof surprise, P/E, 6 and 12-month return and so on) with weights refitted each January on earlier months only. Each January the version (score, 10/20/40 names, keep
1/2/4/8) with the best Sharpe so far is chosen from 84; for 2020 on that is 10 or 20 names, sold when a name leaves the top 80. Equal parts again once a month.
Charged: commission 0.10% a side with NT$20 minimum, sales tax 0.30%, one tick a side, whole lots of 1,000 shares on a NT$3.2m account, limit-locked opens not filled, 21% dividend tax, dead names
from FinMind booked at -30% when they vanish.

## Rolling yearly chain (handed in, whole lots)
| 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 27 | 29 | 36 | 3 | 40 | 44 | 77 | 8 | 113 | 29 | -5 | 34 |

| Test | Return a year / Sharpe / worst fall |
|---|---|
| **Handed in: NT$3.2m, whole lots** | **33.4% / 1.53 / 34%** |
| Same, fractional orders (odd lots), used for the tests below marked * | 40.2 / 1.56 / 40 |
| Without 2023 | 27.7 / 1.32 / 34 |
| 2x costs | 26.8 / 1.27 / 37 |
| Fills 0.5% worse | 26.3 / 1.25 / 37 |
| One session later * | 36.9 / 1.45 / 39 |
| Only names trading NT$200m a day * | 23.4 / 0.89 / 40 |
| 1.5x with 5% financing * | 58.6 / 1.49 / 55, 25% chance of losing half within five years (3% at 1x) |
| 0050 with dividends | 18.3 / 0.93 / 34 |
| Average stock | 10.3 / 0.59 / 34 |
| Round 20's rule, same simulator, monthly * | 28.3 / 1.07 / 33 |
| Round 20's two reviewed books, half each | 29.2 / 1.13 / 36 |

1,949 trades on 543 entry days: 51% winners, average +6.2%, median +0.2%, held 40 sessions. A few big winners pay for all of it.

## Where the gain comes from
- **Speed:** all 84 versions bought on publication against the same 84 bought monthly: +3.9 points a year on average, t 3.6, all 84 ahead, 9 of 13 years positive (not 2014, 2015, 2018, 2019).
  The top 5% of surprises open 2.3% higher before anyone can buy; that part is not reachable and is not in the numbers.
- **Refitted weights:** 28.3% to 33.4% on the monthly calendar. At equal swings the whole change is worth +10.7 points a year over round 20's reviewed books (t 3.2; 8.5 without its best year).
  It lost to them in 2020, 2024 and 2025.
- **Luck:** none of 40 random positive weightings of the same facts had a better Sharpe than the refitted one (random: mean 26.2% / 0.95, best 39.3% / 1.42). So most of the return belongs to the family
  of facts and to Taiwan's market, about a third to the weights. Alpha against 0050: 25.7% a year, t 7.6, beta 0.98 (*).

## What could break it
- **It has trailed the index since 2024:** 64% in all for 2024 to 2026 against 157% for 0050 with dividends. 2025 was -5% while 0050 made 37%.
- The eleven new facts were thought up this week with all years in view. The weights are walk-forward, the list of facts is not. Plan on 20 to 28% a year, not 33%.
- The edge sits in small names: median value traded NT$28.5m a day. With a floor of NT$200m it falls to the market's Sharpe.
- Only 30 to 49% of tradable name-months are bought early (14% in 2018, 27% in 2019, where the notice archive has a hole). The rest have no matched stamp or publish at the deadline and are bought on the old date.
- The stamps were matched by the printed numbers, 99% equal to today's sales figures. Later corrections are not a hidden help.

## Dead
Second board P/E (-2.0 points a year, t -1.0; 27 of 40 random facts did better: leave `tw_sales_tpex` as it is). Season surprise. Industry surprise (after the mix t 1.6). Read-through from
early reporters to late ones: predicts sales, not price. Taiwanese industries on Korean and Japanese stocks (Korea top tenth +0.59% a month, t 1.7). US companies with monthly 8-Ks, 2,712 events of 30 names: no drift.

## Not done
Japanese retailers (kabutan.jp has dated headlines, 3 s crawl delay), Korean 10-day exports by product, Macau casinos, US trucking and car makers' own releases. No history was fetched, so nothing is claimed.

## Live feed
Anue notice list (api.cnyes.com, one request at a time) for the moment and the numbers; TWSE and TPEx open data for sales, P/E and prices. Not checked: whether the open-data sales file fills up day by day
between the 1st and the 12th. The January 2027 round of notices answers that. First version for 2027: score `fm`, 20 names, keep 4 (`live.py`, `data/live.csv`).

Code order: `job_final.sh`, then `final.py`. Trials: `trials.csv` (454 versions).
