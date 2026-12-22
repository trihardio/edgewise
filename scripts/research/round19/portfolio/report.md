# Round 19, portfolio lab: report (2026-12-22)

## Verdict
**Holding the survivors together is the strongest result here. Plan on 14%, 21% or 28% a year for the three accounts, not the tested 30%, 49% and 77%.**
Crypto, IDX and US returns moved independently in 2022-26 (5-day correlations -0.04 to 0.25), so mixing them cut the falls.
2022-26 had been read before, and the list of books was picked after seeing it. The cut from "tested" to "planned" is my estimate of that luck. Nothing here has been traded on paper yet.

## The three accounts
Money moves between the three places once a year. Each book is sized to equal risk in January from earlier data only. Only the crypto part is levered.

| | Steady | Aggressive | Moonshot |
|---|---|---|---|
| Money: crypto / IDX rupiah / US broker | 35 / 35 / 30% | 38 / 40 / 22% | 48 / 40 / 12% |
| Flow Book v2 (share of the whole account) | 22% | 47% | 74% |
| Listing Short 2 | 13% | 29% | 45% |
| IDX Leaders, one-rule version | 11% | 12% | 15% |
| IDX Neural Rank Book | 11% | 12.5% | none |
| IDX Trend State Book | 13% | 15% | none |
| IDX Neural Three / Five with pyramid | none | none | 12% / 12.5% |
| US Leveraged Engine A | 12.5% | 9% | 12% |
| US Discount Snapback | 17.5% | 13% | none |
| Crypto size / total leverage | 1x / 1.0x | 2x / 1.4x | 2.5x / 1.7x |
| Smallest account (Flow Book needs $10,000) | $46,000 | $21,000 | $14,000 |
| **Rolling test 2022 to Nov 2026, a year in dollars** | **29.8%** | **48.9%** | **76.8%** |
| Same in rupiah | 36.8% | 57.0% | 86.3% |
| Sharpe / worst fall / worst month | 2.57 / 10.7% / -6.1% | 2.53 / 13.2% / -4.5% | 2.68 / 15.2% / -4.8% |
| 2022, 23, 24, 25, 26 (%) | +4 +23 +28 +85 +20 | +7 +38 +55 +133 +32 | +5 +60 +79 +258 +53 |
| 2x costs / without 2025 | 21.8% / 18.6% | 37.0% / 32.9% | 59.4% / 47.7% |
| December 1-21, 2026, approximate | -3.6% | -5.4% | -8.0% |
| **Planned: a year, middle (5% to 95%)** | **14.0% (2 to 27)** | **20.8% (5 to 42)** | **28.2% (4 to 63)** |
| Planned: worst fall in 3 years, middle / bad case (1 in 20) | 12% / 24% | 14% / 26% | 19% / 36% |
| Planned: worst month in 3 years, middle / bad case | -6% / -16% | -7% / -17% | -9% / -23% |
| Planned: chance of falling by half in 3 years / of ending 3 years down | under 0.1% / 3% | under 0.1% / 2% | 0.2% / 3% |
| If the plan is half wrong: a year / chance of falling by half | 7.2% / under 0.1% | 10.0% / 0.1% | 12.3% / 2.2% |
| All three places have their worst 21 days together | -13% | -16% | -20% |

Daily series: `returns_steady.csv`, `returns_aggressive.csv`, `returns_moonshot.csv` (account size as in the table, after costs, in dollars).

## What leverage does (aggressive mix; the full table for all mixes is `leverage.csv`)
| Crypto size | Total leverage | Tested a year / worst fall / worst month | Planned a year | Planned bad-case fall | Chance of falling by half in 3 years: planned / half wrong | Crypto money lost if every coin sat at its worst price of 2025-10-10 |
|---|---|---|---|---|---|---|
| 1x | 1.0x | 31% / 9% / -5% | 14% | 25% | 0 / 0% | 34% |
| 1.5x | 1.2x | 40% / 9% / -5% | 18% | 25% | 0 / 0% | 51% |
| **2x** | **1.4x** | **49% / 13% / -5%** | **21%** | **26%** | **0 / 0.1%** | **68%** |
| 2.5x | 1.6x | 59% / 17% / -5% | 24% | 28% | 0 / 0.1% | 86% |
| 3x | 1.8x | 71% / 22% / -8% | 27% | 30% | 0 / 0.3% | all |
| 4x | 2.1x | 97% / 35% / -14% | 34% | 36% | 0.2 / 1.6% | all |
| 5x | 2.5x | 126% / 48% / -20% | 40% | 42% | 0.8 / 4.8% | all |

Moonshot mix at 5x crypto (2.9x in total): tested 149% a year, planned 47%, chance of falling by half 5% as planned and 20% if half wrong.
**Stop at 2.5x.** The low chances from 3x up are flattering: they use daily closes, and a day like 2025-10-10 could close the crypto account inside the day.

## Limits by place
- **IDX:** no margin, whole lots, rupiah. It stays at 1x and at most 40% of the money. The rupiah's fall is in every dollar figure. IDX figures assume about Rp 100m a book.
- **Crypto exchange:** dollars in stablecoins, held on two exchanges. Losing one exchange is the biggest single risk: -17.5% of the steady account, about -24% of the moonshot.
  I assumed 1.5% a year for each; that is a guess. It also explains most of the bad-case months.
- **US broker:** Engine A already holds 3x funds, which brokers let you borrow little against. The closed-end funds could be borrowed against, but at a planned 9% against a loan near 5.5% it is not worth it.
- Rates and margin terms are my working assumptions, not checked with a broker or exchange. Taxes are out, except a 1.3-point dividend tax guess on the closed-end funds.

## How the haircut works
Planned return above cash = the lower of the full-history and 2022-26 mean, times years / (years + 2), times a hindsight factor of 0.3 to 0.8 set from each reviewer's text before any mix was run (`lib.py`).
Results in dollars a year, tested in 2022-26 and planned: Flow 30 and 16, Listing Short 31 and 13, Leaders 41 and 17, Neural Rank 35 and 16, Neural Three 65 and 19, Engine A 34 and 18, Discount Snapback 12 and 9 (simple means).
The bootstrap draws 4,000 three-year paths of the same days for all books, in blocks averaging 21 days.

## Checks
- **Buy and hold** of SPY, Bitcoin and IHSG in equal parts, at the same volatility: 3%, 4% and 5% a year. Return beyond those three: 25%, 42% and 61% a year (t about 6, before any luck cut).
- **Paper books of today** that have a daily series (round 17 Flow Book, Listing Decay, v10, Alt v4) in equal parts: 15.0% a year, Sharpe 1.69, worst fall 10.0%.
  The new Flow Book and Listing Short replace the first two. Leaders and Trend State replace v10 and Alt v4. Trend Majors is already inside Flow Book v2.
- **Leave one out:** Flow Book v2 matters most. Without it the moonshot's worst fall goes from 15% to 37% and the aggressive one's from 13% to 26%.
- **Volatility target:** scaling down only cut the aggressive account from 49% to 38% a year for a fall of 9% instead of 13%, and made the steady Sharpe worse. Left out. Flow Book v2 has its own.
- **Equal units instead of equal risk** gives 30.5%, 43.0% and 72.0%, so the weighting rule is not what makes the result.
- **My frozen main rule failed.** Weights by growth and past return gave Sharpe 2.06 at 1x, against 2.95 for equal risk and 2.93 for equal parts, and fell 40% at 3x.
  I moved to equal risk after seeing that. `FREEZE.md` lists this and every later change.
- Weights do not move when later data is changed; a one-book account equals the book (`check.py`). About 160 combinations were run (`trials.csv`, `trials2.csv`, `leverage.csv`, leave-one-out runs).

## What could break it
1. The books were selected after seeing 2022-26. The rolling chain covers weights only.
2. 2025 made a large part of the result (+85% to +258%).
3. The bootstrap has no 2008 or March 2020. The IDX and US part alone fell 27% to 34% at its worst in 2011-26, and single US books fell 42% to 51%.
4. December 2026 is negative for all three. Two of its parts come from write-ups (Flow -1.84%; Listing Short -4.9%, the worst of the lab's figures), and it uses the 2026 weights.
5. Not modelled: market impact, forced closing of winning shorts, the same IDX stock held by two books, orders too small to fill, moving rupiah to stablecoins beyond a 0.5% charge.
6. 2022 uses the older Flow and Listing books, because the new ones start that year.

## Left out, and why
- **Too large for this account:** options book (needs about $100,000), Macro mix and Trend-carry (whole contracts).
- **Same bet as a book already in:** Flow machine, Engine B, IDX Rescue Book.
- **Low planned return:** Winner picker (its fresh December test failed), rotation, failed bounce, venue fade, cascade, ML book, unlock short, IDX event book. Lock-up fade and Insider Scorecard earned about nothing since 2022.
- **Not tested here:** the HLP vault for idle dollars, and Gap A from round 18.
- A 13-book version with six of these smaller books has a higher Sharpe (3.3 at 2x crypto) but a planned 14% a year, and it needs a much larger account.

## Next step
Run the seven steady and aggressive books on paper, each in its own account, and add up the aggressive weights beside them. Record real spreads and fills. After three months compare each book with its planned return, not its tested one.
