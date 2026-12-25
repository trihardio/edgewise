# Round 23, portfolio lab (25 December 2026)

## Verdict
**This round improves the accounts for real. Read the way round 22 read them, the plan rises from 13.0 / 17.6 / 19.5% a year to 17.2 / 22.6 / 25.0% (steady, aggressive, moonshot), with a slightly smaller bad-case fall.
With the corrected crash reading and the spare coin money in Treasury bills it is 18.4 / 24.0 / 26.3%, and the bad-case fall drops from 25 / 35 / 39% to 19 / 29 / 32%.**

- **Two changes carry it: the Nasdaq day half on spare day-time margin (+2.8 points) and the US Desk in place of Filing Drift (+1.5).** Both are also positive at double costs (+1.1 and +1.4).
- **Bills and the crash reading mostly make it safer:** +2.3 points (steady) and +1.3 (aggressive) at the same fall. Another 0.6 and 1.7 is bookkeeping: round 22 added up the crash losses of two coin books that partly cancel.
- **Netting Flow and Lean pays when trading is dear:** +0.5 / +0.9 with memecoins at 1% a side, but nothing (+0.1 / 0.0) at the 0.15% of the paper accounts. At double costs +2.2 / +4.6 and +0.9 / +1.8.
- **Inside the noise:** the Vote Book to the edge, Neural Three averaged (+0.1 to +0.2 each) and the desk's Session Reports (0.0). They cost nothing, so they stay.
- **If only the small-company part of the desk can run live:** 17.2 / 22.6 / 24.6% with bills, 1.2 to 1.7 points less. Most of the gain survives.
- **If both new US pieces fail** (desk earns only cash, day half nothing), the plan is 12.9 / 18.7 / 19.9%: about round 22's level, with a smaller fall.

The simulator is round 22's, unchanged, and gives its accounts again (44.3 / 61.1 / 69.6% tested). My random paths read round 22's plan as 13.3 / 18.1 / 20.0, that is 0.3 / 0.5 / 0.5 above its review. The numbers in this verdict are lowered by that much. **All tables below are not lowered.**

## 1. What each result adds
Planned growth a year at the same bad-case fall, against the same six books as they run now. Old and new form always come from one simulator. In brackets the least and most of five random seeds. "Tested gain" is 2022 to November 2026 at equal swings, 5% to 95% in blocks of 42 days.
Memecoins at 1% a side. Under 0.5 is noise.

| Change | Steady: 1x / 2x costs | Aggressive: 1x / 2x costs | Tested gain, steady | Tested gain, aggressive | Decision |
|---|---|---|---|---|---|
| **Nasdaq day half on spare margin** | **+2.8 (2.5 to 3.3) / +1.1** | **+2.8 (2.5 to 3.4) / +1.1** | +2.5 (+0.6 to +4.5) | +3.0 (+1.1 to +5.0) | **In** |
| **US Desk for Filing Drift, closing auction and TWM inside** | **+1.5 (1.5 to 1.6) / +1.4** | **+1.5 (1.4 to 1.7) / +1.4** | +1.4 (+0.6 to +2.3) | +1.5 (+0.7 to +2.4) | **In** |
| the same without those two savings | +1.3 / +0.6 | +1.3 / +0.6 | +1.2 (+0.3 to +2.1) | +1.3 (+0.4 to +2.2) | |
| Filing Drift alone, closing auction and TWM | +0.4 / +0.9 | +0.3 / +0.9 | +0.4 (0.0 to +0.8) | +0.4 (0.0 to +0.8) | Spare plan. Already inside the desk |
| **Spare coin money in bills** (against a netted account) | **+2.3 (2.1 to 2.5) / +1.2** | **+1.3 (1.2 to 1.3) / +0.9** | +0.6 (interest) | +0.5 (interest) | **In: half at 1x, 40% at 2x** |
| Crash losses netted instead of added up | +0.6 / +0.2 | +1.7 / +0.5 | 0 | 0 | Bookkeeping, not earnings |
| **Flow and Lean netted, gap 0.05** | **+0.5 (0.4 to 0.7) / +2.2** | **+0.9 (0.7 to 1.2) / +4.6** | +0.8 (+0.4 to +1.2) | +1.8 (+0.9 to +2.7) | **In** |
| the same, memecoins at 0.15% | +0.1 / +0.9 | 0.0 / +1.8 | +0.1 (-0.2 to +0.5) | +0.4 (-0.4 to +1.2) | |
| Vote Book, trade to the edge | +0.2 / +0.3 | +0.1 / +0.3 | +0.6 (0.0 to +1.2) | +0.5 (0.0 to +1.1) | Noise. In, free |
| Neural Three, six versions | +0.2 / +0.5 | +0.2 / +0.5 | +0.8 (-0.4 to +2.0) | +0.4 (-0.8 to +1.6) | Noise. In, calmer |
| **All together, round 22's crash reading** | **+4.7 (4.5 to 5.0) / +5.9** | **+5.0 (4.8 to 5.2) / +8.1** | +5.8 (+3.2 to +8.4) | +7.1 (+4.5 to +9.7) | |
| **All together, netted, with bills** | **+8.9 (8.4 to 9.3) / +8.8** | **+8.9 (8.3 to 9.3) / +11.0** | +6.4 (+3.8 to +9.0) | +7.6 (+5.0 to +10.2) | |

With memecoins at 0.15% all together adds +4.2 / +4.5 (steady, 1x / 2x) and +4.0 / +5.2 (aggressive) on round 22's reading.

**The same bet again**
- "Half off the exchanges" and "Spare coin money in Treasury bills" are one rule. Count it once.
- The US Desk contains Filing Drift. The closing auction and TWM add only 0.2 points inside it at 1x, 0.8 at 2x.
- "US Desk with Engine A inside" is for someone with one US account. Here Engine A stays a book of its own.
- The whole Nasdaq Day Book in QQQ shares needs money of its own and adds 0.6 to 1.3 (its review). The day half alone is better. Never hold both.
- Cost Gap on Big Money Lean is the same rule as in the netted coin account.

**Not in the six books:** the Weak Quarter flag belongs to Rescue, Events and the Opener. Keep it there.

### Later, or not at all
| Result | Added, steady / aggressive (2x costs) | Why not now |
|---|---|---|
| Fix Clock on spare margin, same size as the US money | +1.0 / +1.1 (-0.3 / -0.3) | Lives on cost. Needs a currency account and real quotes first |
| Drug News Short on spare margin, half the US money | +0.4 / +0.7 (-0.8 / -0.6) | Its review: weaker, 6.0% a year instead of 8.2, 0.8% at double costs. Tested gain +0.5 (-0.9 to +2.0): noise. Needs shares to borrow on the morning itself. With money of its own -1.3 / -1.0 |
| Lean with both crowds, in the netted account | +0.2 / +0.6 (+0.3 / +0.5) | Same bet as Lean, small. Needs the Bybit reader |
| Backup Book, for Lean | -0.1 / -0.8 (its review) | A spare, for when Flow or Lean stops |
| Commodity Mix in small contracts | +0.3 / +0.6 (its review) | Tested gain is negative |
| Recovery Leaders as a third IDX book | -1.7 / -2.2 (-1.2 / -1.7) | Good on its own, but takes money from better books |
| Small Coin Carry, five versions | -0.7 / -2.0 (-1.0 / -2.3) | Plans 6% a year |
| Flow Machine, two layers | -0.7 / -3.0 (-1.2 / -3.4) | Same bet as Flow Book |
| Miner All, three bands | -1.4 / -4.7 (-2.2 / -5.6) | Plans 7% |

The last three improve accounts that already run alone on paper, but earn no place here. These three and Drug News Short are measured on round 22's crash reading; the loss of Small Coin Carry in a crash (10%) is my guess.

## 2. The three accounts
Weights come from earlier days only, set each January. These are for January 2027 (`accounts.json`).

| | Steady | Aggressive | Moonshot |
|---|---|---|---|
| Money: coins / IDX rupiah / US broker | 35 / 28 / 37% | 35 / 28 / 37% | 35 / 28 / 37% |
| Flow and Lean, one netted account (positions, share of the whole) | 20 + 15% | 40 + 29% | 45 + 33% |
| Coin money on the two exchanges / in bills | 50 / 50% | 60 / 40% | 70 / 30% |
| IDX Vote Book, to the edge of the band | 17% | 17% | 17% |
| IDX Neural Three, six versions | 11% | 11% | 11% |
| US Leveraged Engine A | 8% | 8% | 10% |
| US Desk | 29% | 29% | 37% |
| Nasdaq day half, by day only, on margin | up to 37% | up to 37% | up to 37% |
| Coin size / US size / total without the day half | 1x / 1x / 1.0x | 2x / 1x / 1.35x | 2.25x / 1.25x / 1.53x |
| **Planned a year, middle (5% to 95%)** | **18.7% (5 to 34)** | **24.5% (5 to 48)** | **26.8% (5 to 54)** |
| **Worst fall in 3 years, middle / bad case (1 in 20)** | **9% / 19%** | **11% / 29%** | **13% / 32%** |
| Worst month, middle / bad case | -4% / -11% | -6% / -21% | -7% / -24% |
| **Chance of losing half in 3 years** / of being down | **under 0.1%** / 1% | **under 0.1%** / 2% | **0.1%** / 2% |
| Planned at double costs / bad case | 11.9% / 22% | 15.6% / 32% | 16.6% / 36% |
| Half of the planned edge / bad case | 10.7% / 23% | 12.4% / 33% | 12.9% / 37% |
| **Round 22's crash reading, no bills: planned / bad case / losing half** | 17.5% / 22% / under 0.1% | 23.1% / 32% / 0.1% | 25.5% / 36% / 0.3% |
| the same at double costs | 10.7% / 26% | 14.3% / 35% | 15.4% / 39% |
| Round 22 as published, same paths | 13.3% / 25% / under 0.1% | 18.1% / 35% / 0.3% | 20.0% / 38% / 0.7% |
| The six books as they run, this round's engines | 13.7% / 24% | 18.7% / 34% | 20.7% / 38% |
| Memecoins at 0.15%: planned / at double costs | 18.9% / 12.7% | 25.1% / 17.4% | 27.4% / 18.7% |
| Small companies only: planned / bad case | 17.5% / 18% | 23.1% / 28% | 25.1% / 31% |
| Tested 2022 to Nov 2026, a year in dollars (rupiah) | 54% (62%) | 74% (84%) | 84% (94%) |
| Tested Sharpe / worst fall / worst month | 4.7 / 6.1% / -1.8% | 4.6 / 6.7% / -3.0% | 4.5 / 7.2% / -3.3% |
| 2022, 23, 24, 25, 26 (%) | +37 +42 +39 +107 +47 | +41 +63 +53 +144 +80 | +45 +73 +61 +160 +93 |
| Tested without 2025 / at double costs | 42% / 45% | 60% / 62% | 69% / 70% |

- **Do not expect the tested figures.** The books and the changes were chosen with these years in view.
- **January's own choice.** If each January had to pick old or new form from earlier days only, it takes the new ones from 2023 on (in 2022 it keeps the old coin form) and ends at the same place: 52.7 against 52.8%, 73.2 against 73.3%. Since 2023 alone the tested gain is +4.6 (+2.1 to +7.0) and +5.8 (+3.3 to +8.3) a year.
- **How returns are cut for luck:** round 22's rule. US Desk: tested 36% a year, planned 15%. Day half: tested 10%, planned 4.7%. Flow 36%, planned 19%. Lean 56%, planned 15%.

## 3. Green days, weeks and months
Calendar days, weekends included. "Expect" is the planned account.

| | Expect: days / weeks / months | At double costs | Round 22, same paths | Tested | Longest red run to expect, days / weeks / months (1 in 20) |
|---|---|---|---|---|---|
| Steady | 54 / 63 / 71% | 52 / 59 / 64% | 54 / 60 / 67% | 60 / 74 / 88% | 8 (11) / 4 (7) / 2 (5) |
| Aggressive | 55 / 62 / 71% | 53 / 59 / 64% | 54 / 59 / 67% | 60 / 75 / 92% | 9 (11) / 5 (7) / 2 (5) |
| Moonshot | 55 / 62 / 70% | 53 / 58 / 64% | 54 / 59 / 66% | 60 / 73 / 92% | 8 (11) / 5 (7) / 3 (5) |

Every-day green is still not on offer. The worst day to expect in three years is -2.1 / -2.7 / -3.0%, and 1 time in 20 it is -9 / -20 / -22% (a coin crash or an exchange that fails).

## 4. Does the day half fit beside the US Desk?
**Yes, at 1x.** I ran both from one desk simulator that records what is open each day, and counted the day half at full size for the whole session, so any smaller position during the day fits too.

| US money at 1x, since 2022 | Margin used without the day half: middle / most | Day half cut on | Its mean size |
|---|---|---|---|
| Small companies at 50% margin, 3x funds 90%, hedge 30%, QQQ 30% | 43% / 75% | 0.3% of days | 1.00 |
| the same, and that day's closing purchases counted too | 43% / 76% | 0.7% | 1.00 |
| Small companies at 100% | 58% / 110% | 30% | 0.88 |
| US at 1.25x (moonshot) | 53% / 94% | 18% | 0.96 |
| US at 1.5x | 64% / 113% | 38% | 0.83 |

- The size must be set each morning: (1 - margin used) / 30%, at most 1x. The margin rates are round assumptions. Ask the broker.
- **Coins:** at 2x the live book once needed 57% of the coin money on the exchanges, at 2.25x 64%. So 60% and 70% are floors, not targets to shave.
- **IDX:** no margin. If the rupiah falls 20%, each account loses 5.6%.
- **Size of the account.** The desk sends about 1,700 orders a year. At 35 cents each that costs 0.1% a year of a $100,000 account, 0.7% of $50,000 and 1.2% of $34,500, on top of the figures above. **The desk is for $100,000 and up. Below $50,000 use Filing Drift alone** (0.3 to 0.5%).
  Lots are small, so orders for the same stock must be added up across the 54 versions, and whole shares will still miss some.

### Leverage (new account, netted, with bills)
| Coins / US size | Planned | Bad-case fall | Chance of half | Half the edge |
|---|---|---|---|---|
| 1x / 1x | 18.5% | 19% | under 0.1% | 10.7% |
| 1.5x / 1x | 21.5% | 24% | under 0.1% | 11.7% |
| 2x / 1x | 24.2% | 29% | under 0.1% | 12.4% |
| 2.25x / 1.25x | 26.4% | 33% | 0.1% | 12.9% |
| 3x / 1x | 29.1% | 41% | 0.9% | 13.1% |
| 4x / 1x | 34.0% | 52% | 6.1% | 13.5% |

If the edge is half of planned, going from 2x to 4x adds 1.1 points and makes losing half 40 times as likely. I left the sizes where they were and took the gain as safety.
Someone who accepts round 22's steady fall of 25% can run coins at 1.5x and plan about 21%.

## 5. Harder cases (planned a year / bad-case fall / chance of losing half)
| | Steady | Aggressive | Moonshot |
|---|---|---|---|
| Coin crash every 5 years, not 10 | 17.3 / 22 / 0.0 | 21.9 / 33 / 0.1 | 23.8 / 37 / 0.4 |
| Coin crash 1.5 times as bad | 18.3 / 23 / 0.0 | 23.9 / 33 / 0.1 | 25.9 / 38 / 0.4 |
| Every coin crash starts a March 2020 | 18.3 / 21 / 0.0 | 24.1 / 31 / 0.1 | 26.3 / 35 / 0.3 |
| Exchange fails 4% a year, not 1.5% | 18.1 / 19 / 0.0 | 23.8 / 29 / 0.0 | 25.9 / 33 / 0.1 |
| Flow Book earns nothing | 14.4 / 20 / 0.0 | 15.4 / 30 / 0.1 | 16.4 / 34 / 0.2 |
| US Desk earns cash only | 14.8 / 21 / 0.0 | 20.6 / 30 / 0.1 | 21.8 / 34 / 0.2 |
| Day half earns nothing | 16.6 / 20 / 0.0 | 22.4 / 30 / 0.1 | 24.7 / 33 / 0.1 |
| Desk and day half earn half of planned | 15.7 / 20 / 0.0 | 21.5 / 30 / 0.1 | 23.2 / 34 / 0.2 |
| Both fail | 12.9 / 22 / 0.0 | 18.7 / 31 / 0.1 | 19.9 / 35 / 0.4 |
| Each book without its best year | 14.9 / 20 / 0.0 | 18.7 / 30 / 0.1 | 20.2 / 34 / 0.2 |

**Flow Book still carries the levered accounts.** The US books are no longer one bet: weekly, the day half stands at -0.09 to the desk and 0.25 to Engine A. The two IDX books stay close to one bet (0.64).

## 6. What could be wrong
- **The day half is fading.** 2026 made 2.6%, and 0.7% at double costs. My plan counts 4.7% a year.
- **The desk lives on the opening price.** Its gain fades within minutes, and real auctions before 2022 were never measured.
- **The lower sale cost of the closing auction is a charge, not a result.** Paper has to confirm it. Without it and TWM the desk adds 1.3 / 0.6, not 1.5 / 1.4.
- **The crash reading rests on one day** (10 October 2025) and a guess of one crash in ten years.
- Lean enters the tested account only in January 2025, as in round 22. The saving of the netted account is counted from July 2024, about 0.1 point too much in that half year.
- Paying for the monthly evening-out takes 0.0 / 0.6 / 0.9 points off the tested return. It is not in the plan table; the lowered numbers in the verdict cover about half of it.
- **Not checked:** real margin tables, whether a broker lets the day half run on this margin, whole shares, taxes, market impact, moving money between broker and exchange, December 2026. This lab checked itself; nobody has rebuilt it yet.

## For the lead
1. **Build order by gain:** day half on spare margin (needs the size rule above and one US account that knows both), US Desk with TWM and closing-auction sales, coin account with bills, netted coins, then the two IDX changes.
2. **A paper day half with money of its own does not test this plan.** What counts is its return on top of the US account. Report it as a share of the US money.
3. **Keep and drop.** Judge the day half after 250 sessions: under 0% after costs, it goes. Judge the desk after about 400 Report Day trades by its mean over IWM. If it is under zero, fall back to Filing Drift with TWM.
4. Quote **18, 24 and 26%** with "half the edge: 11, 12 and 13%" beside it, never the tested 54 to 84%.

**Tries:** 163 account versions in `trials.csv` (`changes_0.csv` memecoins 1%, `changes_1.csv` 0.15%, `accounts.csv`, `data/p3_*.txt`, `data/p6.txt`).
**Files:** `accounts.json` (weights), `returns_steady.csv`, `returns_aggressive.csv`, `returns_moonshot.csv` (netted, with bills, memecoins 1%), `green.csv`.
**To rerun**, through `scripts/heavy.py`: `s_coin.py`, `s_idx.py`, `s_us.py`, `p0.py` (checks), `p1.py 0`, `p1.py 1`, `p2.py`, `p3.py moon|extra|hard|roll`, `p4.py`, `p5.py`, `p6.py`, `trials.py`. Everything runs in under ten minutes.
