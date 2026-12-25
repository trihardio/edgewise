# flow_alarm: when to stop the Flow Book, and every other book (round 23, 25 December 2026)

## The rule
**Take a book's money out when its paper account is 1.25 of its planned yearly swings under its top (Flow Book: 18.1%). Put it in Treasury bills, not into the other books. The book runs on on paper and gets its money back once it is less than half that far under its top (9.1%).**
It needs the daily returns the app already stores and one frozen number per account. `alarm.py` is the function, `readings_fall.csv` the reading, `alarm_accounts.csv` the error rates of 68 accounts.
It would replace the present stop (1.25 x the tested worst fall, closed for good). It is insurance: on the real days of 2022 to 2026, when none of the six books died, it cost money.

## Reading today: no coin book to stop
| Account | December | Under its top | Line | State |
|---|---|---|---|---|
| Flow Book v2 | -1.6% | 3.7% | 18.1% | held |
| Big Money Lean | +2.7% | 6.3% | 30.8% | held |
| Lean OKX | +4.2% | 5.2% | 25.2% | held |
| Both leans in one (tested file, to 22 December) | +1.8% | 4.7% | 22.6% | held |
| ML Book | -3.6% | 4.6% | 11.5% | held |
| Winner Picker | -8.5% | 9.3% | 18.2% | held, half way |

- Tested days to 30 November, then December on the live code, then the paper days after it. The tested days flatter, because the books were picked on them.
- A Bayes reading of the same days puts the chance that Flow is dead at 6% before December and 8% after it. From an even-handed 20%, December alone moves it to 24%.
- **A bad December is no warning.** After its worst 24-day stretches since 2022 Flow made a Sharpe of 2.4 in the next 21 days (all days 2.1), and 2.5 when the other flow books had fallen too. About 14 separate cases.
- Of 68 accounts 11 would be out, mostly on their tested days: Venue Fade, Engine A and B, Insider Scorecard, Trend State, Rescue, Event Book, Small-Coin Carry and the three Taiwan books. Engine A depends on the swing used: out with the 28% of the paper rules, in with the portfolio's 35%.

## Six kinds of alarm, on the Flow Book
Real days: on 179 death days from July 2022 to November 2025 the signal was replaced by each of 24 shuffled ones (middle Sharpe -0.3, costs still paid). Planned paths: 5 years at 16.7% a year; points of account growth a year against never stopping, freed money spread over the other books.

| Rule | Days to act (real) | Lost by then, % of the book | Real living book stopped within a year | Planned living book stopped, 1 / 5 years | Points at 0 / 10 / 20 / 30% deaths a year |
|---|---|---|---|---|---|
| Fall of 1.0 swing | 217 | 7.4 | 0% | 20 / 76% | -0.3 / +0.4 / +0.9 / +1.3 |
| **Fall of 1.25 swings** | **332** | **10.0** | **0%** | **9 / 47%** | **-0.2 / +0.4 / +0.9 / +1.2** |
| Sharpe of the last 180 days under -0.5 | 154 | 4.1 | 9% | 46 / 98% | -0.5 / +0.1 / +0.6 / +0.9 |
| Sharpe of the last 365 days under 0 | 273 | 6.5 | 0% | 0 / 87% | -0.5 / +0.3 / +0.9 / +1.3 |
| Costs above gross profit, 365 days | 273 | 6.5 | 0% | 0 / 87% | -0.4 / +0.3 / +0.8 / +1.2 |
| CUSUM at 2 | 245 | 6.9 | 0% | 18 / 74% | -0.3 / +0.3 / +0.8 / +1.1 |
| Bayes, chance of death over 55% | 340 | 8.2 | 0% | 11 / 63% | -0.3 / +0.4 / +1.0 / +1.5 |
| Bayes, money and signal ranks | 332 | 7.4 | 0% | not run | not run |
| Bayes, signal ranks alone | 542 | 7.9 | 0% | not run | not run |

- **The signal's rank correlation is not faster than profit.** Yearly evidence (mean over swing): profit 2.4, rank correlation with the next day 1.8 to 1.9, returns in units of each coin's swing 2.7. A hundred coins a day are not a hundred bets. Together they brought the exit 8 days forward.
- **The other flow books add little:** evidence 1.07 a year from Flow alone, 1.36 from seven coin books when all die together. Taking market, momentum, size and funding out of the returns does not help (2.8 becomes 2.3 to 2.9).
- **No rule sees half a death**, and it need not: Flow with half its signal shuffled still made 25% a year on the real days.
- Every rule but one needs 7 to 18 months on the real days. The 180-day rule is faster and stops a sound book, at its planned return, in 46% of first years.

## The whole account: six books, any of which may die
Round 22's planned 3-year paths (this copy: 17.8% a year at a 33.7% bad case; the original 18.0 at 34.8). Points of planned growth at the bad-case fall of never stopping, coins 1x / 2x.

| Chance a year that a book dies | none | 10% | 20% | 30% |
|---|---|---|---|---|
| **Fall 1.25, bills** | **+0.1 / 0.0** | **+1.4 / +1.6** | **+2.2 / +2.6** | **+2.6 / +3.3** |
| Fall 1.25, money to the other books | -0.8 / -1.0 | +0.6 / +0.7 | +1.3 / +1.7 | +1.5 / +2.0 |
| Fall 1.0, bills | +0.1 / -0.2 | +1.6 / +1.9 | +2.6 / +3.3 | +3.3 / +4.0 |
| Today's stop, for good, bills | +0.3 / -1.3 | +1.4 / +0.8 | +2.1 / +2.1 | +2.4 / +2.9 |
| Bayes 0.45, bills | -0.6 / -1.1 | +1.3 / +1.3 | +2.4 / +2.9 | +3.2 / +4.0 |
| Knowing it at once, bills | 0 | +3.2 / +4.1 | +5.6 / +7.2 | +7.4 / +9.4 |
| Placebo: the same stops from other paths | -0.7 / -1.1 | -0.4 / -0.7 | +0.1 / -0.1 | +0.5 / +0.4 |

- Seeds differ by 0.2 in the middle, 1.0 at most. **Plain growth, coins 2x:** without deaths the alarm lowers the plan from 17.8 to 16.1% and the bad case from 33.7 to 30.0%; at 20% deaths it is 10.6% at 30.4% against 9.8% at 39.3%.
- At 20% deaths: coin books dying together +2.2 / +2.6, a fade over a year +1.6 / +1.8, half deaths +0.5 / +0.5, edges that return (50% a year) +1.3 / +1.5.
- Watching Flow alone (1.0 swing) adds +0.5 to +0.9 at 10 to 30% deaths, coins 2x. Most of the gain comes from watching all six.
- **Why bills:** a dead Flow Book still held costs 10.3 points at coins 2x, a living one left out costs 1.6. Spreading its money makes the rest too concentrated.
- **Only Flow dies, on the first day, coins 2x:** held to the end 8.1% a year at a 40% bad case; with the alarm on all books 9.1% at 30%; on Flow alone 10.5% at 33%; out at once 12.6% at 25%. So the alarm wins back about a quarter to half of the lost growth, and most of the fall.

## What it costs when nothing dies (January 2022 to November 2026, weights and swings from earlier days)
| Coins | Without | With | 2x costs, without and with | Gain at equal swings |
|---|---|---|---|---|
| 1x | 43.3%, Sharpe 4.15, fall 8.1% | 40.7%, 4.04, 8.7% | 35.1%, 30.6% | -0.9 a year (t -1.0) |
| 2x | 59.1%, 4.17, 9.2% | 56.3%, 4.07, 9.8% | 48.0%, 43.1% | -1.1 (t -1.2) |

It stopped the Vote Book on 10% of days, Neural Three on 9%, Engine A on 2%, the others never. These returns are no forecast: the books were chosen because they survived. By year with the alarm, 1x: +14 +27 +34 +96 +42.

## Verdict
**MOONSHOT: insurance, not an edge.** It loses in the rolling test and earns only if books really die. No sample here holds a proven death, so nobody can say how often that happens. After bad stretches real coin books did not get worse; Jakarta books did a little (the next month was still positive).
I set the line after seeing both tables: 1.0 plans 0.2 to 0.7 points more if books die and costs 1.9 to 2.2 tested points more if they do not. Every line from 0.75 to 2 gains once 10% die; the placebo was run at 1.0 and 1.25.

## For the 68 accounts
Middle account with a planned Sharpe over 0.9: a living book is stopped within a year in 19% of cases, a dead one after 284 days, 63% within a year. Under 0.3: 29%, 382 days, 48%. Flow v2: 8%, 392 days, 45%.
On paper "stopped" should mean "no real money", never closed: the way back needs the paper returns. The check dates of `pass_drop.csv` stay; this adds a daily reading between them.

## Live source and weak points
Daily returns in `data/portfolio/forward-bot*/`; `config/paper_rules.yaml` needs one more field, the planned yearly swing. A new paper account starts with a top of zero, so it reads only its own days.
Weak: a planned swing that is too small stops good books; one crash day (10 October 2025 at the lows costs Flow 27%) trips the line by itself; a stop comes about a year after the death.
