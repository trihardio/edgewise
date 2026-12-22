# Round 18, portfolio lab: report (2026-12-22)

## Verdict
**Running them together helps, but by less than the raw numbers say, and the frozen test is not passed.** At the same drawdown (bootstrap 95th percentile, 15%)
the equal-risk book makes 26.6% a year against 21.1% for the best sleeve alone (v10). With the means cut for luck and tuning (H50+) it is 5.6% against 5.1%
(Gap A, which cannot be sized up) and 4.6% (Flow Book). It wins 56% and 62% of the paired bootstrap paths; I had asked for 90%. So: not shown.
What does hold: the six sleeves are about three separate bets, and their bad days do not coincide across markets.
**No number here is unseen evidence.** Every sleeve's window had been read before; IDX 2018-26 are tuning years.

## What was combined
Six sleeves that passed something, daily, marked to market, 2021-01-01 to 2026-11-27 (`sleeves.py`, `daily.csv`). My rebuild matches round 17: Flow Sharpe 1.67 / dd 11.3%
in 2024-26; Gap A +5.6%/yr (1.4% at 2x cost); Listing +0.197R; v10 34.9%/yr (35.0% published); hit A 17.6%, hit B 12.5%.

| One unit alone | A year | Vol | Sharpe | Drawdown | 2021-23 / 2024-26 a year | A year after H50+ |
|---|---|---|---|---|---|---|
| Flow Book, 1x gross | 30.4% | 17.1% | 1.64 | 14.0% | 29.4 / 31.4 | 13.4% |
| Gap A, whole account | 10.5% | 1.6% | 6.19 | 0.6% | 15.6 / 5.6 | 5.1% |
| Listing Decay v0, 0.25% risk | 6.5% | 5.1% | 1.27 | 4.9% | 2.0 / 11.4 | 3.1% |
| IDX v10, 1% risk | 42.0% | 18.7% | 1.96 | 21.6% | 46.1 / 37.9 | 7.7% |
| IDX Alt v4, 1% risk | 30.6% | 17.9% | 1.58 | 24.9% | 34.6 / 26.7 | 5.6% |
| IDX hit-rate B, 1% risk | 12.3% | 12.9% | 0.96 | 26.4% | 17.4 / 7.3 | 5.5% |

H50 cuts every mean by half; H50+ cuts v10 and Alt v4 by 75%. Hit-rate A (failed its drawdown line) and V36 (unpassed) are in `out_loo.txt` only. LIT NQ is out: its file ends in 2022.

## Do they fall together? (`out_corr.txt`, 5-day returns)
| | All | IHSG down months | Worst 20 days of the first: the other's mean move, in its own daily sds |
|---|---|---|---|
| v10 and Alt v4 | 0.77 | 0.75 | -2.5 |
| v10 and hit B | 0.59 | 0.68 | -3.4 |
| Flow and Listing | 0.39 | 0.32 | -0.1 (Listing's worst days: Flow -1.0) |
| Flow and Gap A | 0.22 | 0.15 | 0.0 |
| Any crypto and any IDX sleeve | -0.03 to 0.15 | -0.05 to 0.15 | -0.3 to +0.5 |

- **The IDX sleeves are one bet.** 28 and 29 January 2026 hit all of them (v10 -9.4% and -6.5% in two days). Adding a third IDX breakout rule adds little.
- Listing is half a cousin of the Flow Book: both are short weak alts. In Listing's worst tenth of weeks, Flow is in its own worst tenth 26% of the time (10% = unrelated).

## The three frozen rules (volatility budget B = 20%, `out_base.txt`)
| | A year | Sharpe | Drawdown | Bootstrap: a year 5th to 95th | Sharpe 5th to 95th | Drawdown 95th |
|---|---|---|---|---|---|---|
| R1 equal risk | 29.0% | 2.51 | 12.1% | 19 to 41 | 1.8 to 3.3 | 16.4% |
| **R2 equal risk, correlations halved** | **29.0%** | **2.58** | **11.5%** | 19 to 40 | 1.9 to 3.3 | 15.8% |
| R3 = R2 + volatility target + brake | 25.2% | 2.41 | 10.5% | 17 to 36 | 1.7 to 3.2 | 14.5% |
| R2, H50 | 11.7% | 1.15 | 16.8% | 3 to 22 | 0.4 to 1.9 | 25.0% |
| **R2, H50+** | **8.5%** | **0.86** | 21.7% | 0.4 to 18 | 0.1 to 1.6 | 29.0% |
| R3, H50+ | 5.6% | 0.69 | 21.8% | -0.8 to 14 | -0.1 to 1.5 | 25.9% |
- R2 by year: 61.7, 20.3, 5.8, 22.6, 68.0, 6.1%. 2021-23 27.2%, 2024-26 30.8%. 2x costs 22.2%, Sharpe 2.04. Without the best 10 days 22.8%.
- **The volatility target and the brake together cost money** in all three haircut cases. Do not add them.
Leave one out, R2 at B 20%, Sharpe H0 / H50+ (all six: 2.58 / 0.86): no Flow 2.26 / 0.67; no Gap A 2.46 / 0.83; no Listing 2.34 / 0.84;
no v10 2.42 / 0.88; no Alt v4 2.60 / 0.93; no hit B 2.71 / 0.76. **Flow is the one the book cannot lose.** Alt v4 adds nothing beside v10.
## Sizing (`sizing.csv`, `out_size.txt`, `out_kelly.txt`)
Yearly return when sized to a bootstrap 95th percentile drawdown of 10 / 15 / 20 / 25%, inside the money limits (no loans on IDX, spot paid in full):

| | No haircut | H50+ (plan with this) |
|---|---|---|
| **R2 book** | 20.0 / 26.6 / 39.8* / 39.8* | **4.4 / 5.6 / 6.3 / 7.2** |
| Flow Book | 10.0 / 15.5 / 21.5 / 27.9 | 3.0 / 4.6 / 6.2 / 7.9 |
| Gap A | 10.5* at every level | 5.1* at every level |
| Listing | 7.1 / 10.9 / 15.0 / 19.3 | 2.2 / 3.4 / 4.6 / 5.7 |
| v10 | 13.5 / 21.1 / 29.4 / 38.6 | 1.2 / 1.9 / 2.5 / 3.2 |
| Alt v4 | 8.8 / 13.7 / 18.9 / 24.6 | 0.9 / 1.4 / 1.9 / 2.3 |
| Hit B | 2.8 / 4.3 / 5.8 / 7.4 | 1.0 / 1.5 / 2.1 / 2.6 |

*Size limit. At 25% under H50+, Flow alone beats the book.
- **More size stops helping at about B = 20%.** Doubling B to 40% lifts H50+ from 8.5% to 9.0% a year and the 95th percentile drawdown from 29% to 33% (`out_b40.txt`).
- Kelly on haircut means is unusable: half Kelly has a 95th percentile drawdown of 61 to 81% for every sleeve and for the book. One eighth Kelly still gives 20 to 31%.
## What each limit of `config/risk.yaml` costs (`out_caps.txt`, R2)
| Limit alone | B 20%, no haircut (29.0%) | B 20%, H50+ (8.5%) | Plan size B 8.8%: 17.8% / 5.6% |
|---|---|---|---|
| Crypto alts 15% (every leg counted) | 22.1% | 6.6% | **8.9% / 2.3%** |
| Open risk 5% | 23.9% | 5.6% | 17.6% / 5.5% |
| IDX stocks 60% | 27.5% | 7.5% | no cost |
| Crypto majors 30% | no cost | no cost | no cost |
| Halt at a 15% fall | never fires | 9.1% (luck of the dates) | never fires |
| **All together** | **18.2%** | **3.9%** | **8.9% / 2.3%** |
| All, long legs only | 21.5% | 5.1% | 10.8% / 3.1% |

- **The 15% alts limit binds on 85% of days at B 20%** and blocks Gap A and the Flow Book, although both are hedged. It is the expensive one at a sensible size.
- 20% a position is already inside the IDX sleeves. `risk.py:135` lists the bucket and open-risk limits as not checked; paper skips them (D-108).
## Allocation to run on paper
R2 at B 8.8%, the size whose H50+ drawdown is 15% in one pot. Written **after** I saw R1 to R3: two accounts, no transfers, Gap A on idle crypto money. December 2026 weights:

| Account | Sleeve | Setting | Today on paper |
|---|---|---|---|
| Crypto, 67% of the money | Gap A | 82% of the account (about 25 of 30 pairs) | not running |
| | Flow Book | 0.18x gross | 1x of its own account |
| | Listing Decay Short v0 | 0.23% risk a trade | 1% |
| IDX, 33% of the money | v10 | 0.20% risk a trade | about 0.3% |
| | Alt v4 | 0.21% | about 0.3% |
| | Hit-rate B | 0.24% | not running |

Settings: `allocation.csv` (reset each month). The 33% is R2's average IDX share over the same years: a little hindsight.

| Before / after (`out_after.txt`) | A year | Sharpe | Drawdown, real / 95th | Bootstrap range a year |
|---|---|---|---|---|
| Today, three equal accounts, no haircut | 23.6% | 2.26 | 6.5 / 12.0% | 16 to 32 |
| **Plan, no haircut** | **17.6%** | **3.40** | 5.5 / 5.7% | 13 to 23 |
| Today, H50+ | 8.0% | 0.85 | 17.2 / 23.2% | 2 to 15 |
| **Plan, H50+** | **6.3%** | **1.34** | 7.8 / 10.7% | **2 to 11** |
| Today shrunk to the plan's drawdown, H50+ | 3.8% | 0.88 | 7.2 / 10.7% | 1 to 7 |
| Plan without Gap A, H50+ | 3.4% | 0.73 | 10.9 / 14.8% | 0 to 7 |

- **The plan earns less than today in money**, with half the drawdown. At equal drawdown it earns more in 92% of paths (H50+), but it was written after the fact.
- **That gain is Gap A.** Without it the plan is no better than today shrunk. Gap A earned 5.6%/yr in 2024-26, 1.4% at 2x cost, and -2.0% if every crash fill is the worst price of its minute.
- Plan at 2x costs 12.1%. By year 44, 10, 7, 18, 26, 3%. Worst month -1.5%; 11 of 71 months red. Expect 2 to 11% a year; a 2021 or 2025 would beat that.
- "Today" is only the passed rules at today's sizes. The real paper accounts also hold unpassed rules, which made the losses so far.
- Real money: Rp 100m is $5,441 (ECB, 2026-12-21), so today IDX is 2.6% of the paper dollars, not a third. The rupiah lost 4.4% a year to the dollar in 2021-26:
  R2 at B 8.8% falls from 5.6% to 4.1% a year in dollars (H50+).
## Not tested, and known gaps
- Marks are daily. Falls inside a day are missed. Listing takes the study's own result on its exit day. V36 has no marks between entry and expiry.
- An IDX session closes at 09:00 UTC, 15 hours before the crypto mark, so same-day correlations are blurred; 5-day ones are the ones to read.
- IDX prices are today's listed stocks (survivors). The three IDX rules may hold the same stock at once; positions were not netted.
- Listing at 2x costs is an extra charge from fees and slippage (+0.162R; the study says 0.163). Limits shrink positions pro rata, not trade by trade.
- One fix after the first look: the limit runs had charged trading costs for every daily shrink. I removed that charge (all limits, B 20%, H50+: 3.0% before, 3.9% now).
- Exchange failure, minimum order sizes and rupiah to USDT transfers are not in any number. Checks (`out_check.txt`): weights do not move when later data is changed (6 of 6); one-sleeve book equals the sleeve. Versions: 5 (`versions.csv`), 4 of them frozen.
## Suggestion to the lead
Put Gap A on paper first: it is the only change here that adds return at the same drawdown, and its crash fill is the one thing history cannot settle.
**For Rassam to decide:** should `crypto_alts: 15` count hedged pairs in full? Nothing changes until he says so.
