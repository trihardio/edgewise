# Review of lab ndx_rules (25 December 2026)

**Both are WEAKER than claimed. Neither clearly beats QQQ at equal swings in a rolling test. Thrown Out has a real event behind it, Notice Night too, but the rule that paid Notice Night ended in May 2026.**

I built Thrown Out and the waiting line of Notice Night from the description and raw data (Wikipedia's change table, Yahoo bars, defeatbeta values, round 19's dead companies) before opening the lab's code.
The night test itself (`notice.py`) came after reading it, and the weight flags and December forecast in most rows are the lab's.

## Notice Night: WEAKER
| Version (rolling choice each January, 0.12% a night) | Over bills a year | t | Without best 3 nights | Costs doubled |
|---|---|---|---|---|
| Lab's picks in my code | +2.55% | 2.0 | +0.96% | +1.58% |
| Same line, no depositary shares at all (corrected file) | +2.17% | 1.5 | +0.10% | +1.21% |
| My line and flags, no hand figures | +1.45% | 1.2 | 0.00% | +0.45% |
| My line and flags, with the lab's listed-class shares | +3.06% | 1.8 | +0.56% | +2.04% |
| Lab's line, PDD allowed only from July 2020 | +3.42% | 2.1 | +1.18% | +2.36% |
| My line, every depositary share allowed (lab's flags) | +3.91% | 2.6 | +2.23% | +2.51% |

- Corrected file: 4.22% a year with bills, Sharpe over bills 0.43, fall 5.5%.
- The lab's arithmetic is right: 95 nights, 4.60% with bills, Sharpe 0.58, fall 5.5%, QQQ plus bills at the same swings 5.47%.
- The lab bars depositary shares but keeps PDD, ARM and AZN, three that were named later. That choice did not inflate the total: other consistent rules give 1.4 to 3.9% a year. It shows how loose the number is.
- The cause is real. On 17 nights the first in line was named that evening: +1.97% v QQQ (t 3.0). On the other 108 nights: +0.10% (t 0.9).
- A few nights carry it: Shopify 12 May 2025 +9.4% (QQQ itself rose 3.9% that night), PDD 17 August 2020 +6.1%, ARM 13 May 2024 +4.3% (no Nasdaq notice that evening). In the corrected file DexCom's
  +12.4% on 14 February 2020 stands out; it came with no Nasdaq notice. Leaving that night out changes the later choices too: +1.43% a year, t 1.3.
- Of the lab's 79 flagged months, 47 disappear when nine names are removed by hand. With the raw flags the chain makes +1.58% (t 1.4). Several have share counts broken by splits, but I did not check all nine; live use needs the true weights.
- Only two dates of the rolling record (June and December 2026) belong to the rule that trades from now on. The other 93 nights come from the ended rule or its December form. The live rule is untested.
- Gap to my own line: same first pick in 68% of months with the class figures, 58% without. The differences are mostly PDD, TEAM, ZM and ABNB: how much of the company counts.

## Thrown Out: WEAKER
| | Lab | Mine |
|---|---|---|
| 125 sessions v QQQ, by date | +22.3%, t 2.6, 35 names, 31 dates | +20.0%, t 2.4, 37 names, 30 dates |
| Rolling book a year | 23.9% | 21.0% (QQQ 18.8%, QQQ at the same swings 20.3%) |
| Sharpe over bills | 0.89 | 0.80 (QQQ 0.78) |
| Worst fall | 44% | 42% |
| Lead over QQQ, t | 1.1 | 0.56 |
| No choice, average of the four holds | 28.5%, t 2.4 | 28.6%, t 2.3 |

- The event holds. Ten US stocks of the same size and one-year return on the same day made -1.4% v QQQ: difference +24.3% (t 2.7), before 2026 +19.3% (t 3.1). The control list has survivors only, which favours the control.
- Buying at the first day's close instead of the open: +17.8% (t 2.3), so the opening-price problem does not matter here.
- Holds of 80 to 160 sessions give +16 to +23% (34 names), so 125 is the best of a broad group and not a lone peak.
- One number per half-year (20 of them) gives +16.1%, t 2.2. Before May 2025: +9.6%, t 1.6. Half of the case is the last 20 months.
- The rolling book is the weak part. Leaving out two names at random (20 draws) moves it between 20.7 and 27.6% a year. To 2025 mine made 20.3% against 19.5% for QQQ, with a deeper fall.
- The no-choice average has alpha 9.8% a year (t 2.8, beta 0.90) but was looked at after the rolling one. To 2025 its lead has t 1.4.
- December leavers: -1.0% by date (t -0.2). No effect, as the lab said.
- Sameness: 0.70 daily with `round20/us_fundamentals/returns_filing_drift_spy.csv`; the no-choice version 0.72, which the check calls the same bet.

Why the two books differ: the lab has no price for Willis Towers Watson (-9% after 125 sessions) and leaves out LMCK, BATRA and BATRK (+49, +24, +23%); it says neither in the claim. It keeps Linear Technology, whose
takeover by Analog Devices was already signed. It resets the places to one fifth every day without a charge; I trade only when a name comes or goes. I have no price for Randgold (-6% in the lab's table) and eight December leavers, Viacom, Shire and BlackBerry among them.

## Not checked
- Auction prices against Yahoo's open for the Notice Night exits.
- How many PDD shares were depositary shares in each year: SEC's archive refused the script. "Only from July 2020" is my assumption.
- The December forecast's ranks (I used the lab's names), and the notice hour, from the lab's sources.
- Thrown Out for 2007 to 2011: four of the five leavers have no free price.

## Files
`leavers.py`, `get.py`, `db.py`, `line.py`, `picks.py`, `notice.py`, `own.py`, `why.py`, `flags.py` (Notice Night), `thrown.py`, `thrown2.py`, `thrown3.py`, `dead.py`, `last.py` (Thrown Out); outputs in `data/*.txt`.
Returns: `returns_notice_night_corrected.csv`, `returns_thrown_out_rebuild.csv`, `returns_thrown_out_no_choice.csv`.
